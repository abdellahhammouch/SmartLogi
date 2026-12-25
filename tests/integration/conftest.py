import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.passwords import hash_password
from app.main import app
from app.modules.auth.models import Utilisateur
from app.modules.auth.roles import RoleUtilisateur
from app.modules.chatbot.router import get_chatbot_service
from app.modules.chatbot.service import ChatbotService

_url = make_url(settings.database_url)
test_engine = create_engine(_url.set(database=f"{_url.database}_test"))
TestSession = sessionmaker(bind=test_engine)

MOT_DE_PASSE = "MotDePasse123!"
_HASH = hash_password(MOT_DE_PASSE)


class FakeLLM:
    async def chat(self, messages: list[dict[str, str]]) -> str:
        return "Réponse de test"


@pytest.fixture(scope="session", autouse=True)
def schema():
    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)
    yield
    Base.metadata.drop_all(test_engine)


@pytest.fixture(autouse=True)
def environnement():
    def override_get_db():
        with TestSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_chatbot_service] = lambda: ChatbotService(FakeLLM())
    yield
    app.dependency_overrides.clear()
    tables = ", ".join(f'"{t.name}"' for t in Base.metadata.sorted_tables)
    with test_engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


def _connecter(email: str) -> TestClient:
    reponse = TestClient(app).post(
        "/auth/login", data={"username": email, "password": MOT_DE_PASSE}
    )
    assert reponse.status_code == 200, reponse.text
    token = reponse.json()["access_token"]
    return TestClient(app, headers={"Authorization": f"Bearer {token}"})


@pytest.fixture
def mot_de_passe() -> str:
    return MOT_DE_PASSE


@pytest.fixture
def db():
    with TestSession() as session:
        yield session


@pytest.fixture
def anonyme() -> TestClient:
    return TestClient(app)


@pytest.fixture
def gestionnaire() -> TestClient:
    with TestSession() as session:
        session.add(
            Utilisateur(
                email="gestionnaire@test.ma",
                mot_de_passe_hash=_HASH,
                role=RoleUtilisateur.GESTIONNAIRE,
            )
        )
        session.commit()
    return _connecter("gestionnaire@test.ma")


@pytest.fixture
def nouvel_expediteur():
    def _creer(email: str = "sara.tazi@test.ma", telephone: str = "0661000001") -> TestClient:
        reponse = TestClient(app).post(
            "/auth/register",
            json={
                "nom": "Tazi",
                "prenom": "Sara",
                "email": email,
                "telephone": telephone,
                "adresse": "12 rue Hassan II, Casablanca",
                "password": MOT_DE_PASSE,
            },
        )
        assert reponse.status_code == 201, reponse.text
        return _connecter(email)

    return _creer


@pytest.fixture
def expediteur(nouvel_expediteur) -> TestClient:
    return nouvel_expediteur()


@pytest.fixture
def id_expediteur(expediteur) -> int:
    return expediteur.get("/auth/me").json()["id_client_expediteur"]


@pytest.fixture
def zone(gestionnaire) -> dict:
    reponse = gestionnaire.post("/zones", json={"nom": "Casablanca Centre", "code_postal": "20000"})
    assert reponse.status_code == 201, reponse.text
    return reponse.json()


@pytest.fixture
def livreur(gestionnaire, zone) -> dict:
    reponse = gestionnaire.post(
        "/livreurs",
        json={
            "nom": "Alami",
            "prenom": "Ahmed",
            "telephone": "0612345678",
            "vehicule": "Moto",
            "id_zone": zone["id"],
        },
    )
    assert reponse.status_code == 201, reponse.text
    return reponse.json()


@pytest.fixture
def livreur_connecte(gestionnaire, livreur) -> TestClient:
    reponse = gestionnaire.post(
        f"/livreurs/{livreur['id']}/compte",
        json={"email": "ahmed@test.ma", "password": MOT_DE_PASSE},
    )
    assert reponse.status_code == 201, reponse.text
    return _connecter("ahmed@test.ma")


@pytest.fixture
def destinataire(expediteur) -> dict:
    reponse = expediteur.post(
        "/destinataires",
        json={
            "nom": "Benani",
            "prenom": "Omar",
            "email": "omar.benani@test.ma",
            "telephone": "0661000002",
            "adresse": "5 avenue Mohammed V, Rabat",
        },
    )
    assert reponse.status_code == 201, reponse.text
    return reponse.json()


@pytest.fixture
def creer_colis(expediteur, destinataire, zone):
    def _creer(**changes) -> dict:
        payload = {
            "description": "Documents",
            "poids": 1.5,
            "priorite": "normale",
            "ville_destination": "Casablanca",
            "id_destinataire": destinataire["id"],
            "id_zone": zone["id"],
        } | changes
        reponse = expediteur.post("/colis", json=payload)
        assert reponse.status_code == 201, reponse.text
        return reponse.json()

    return _creer
