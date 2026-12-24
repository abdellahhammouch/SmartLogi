from datetime import UTC, datetime, timedelta

import jwt
from sqlalchemy import update

from app.core.config import settings
from app.modules.auth.models import Utilisateur

INSCRIPTION = {
    "nom": "Tazi",
    "prenom": "Sara",
    "email": "sara.tazi@test.ma",
    "telephone": "0661000001",
    "adresse": "12 rue Hassan II, Casablanca",
    "password": "MotDePasse123!",
}


def test_inscription(anonyme):
    reponse = anonyme.post("/auth/register", json=INSCRIPTION)
    assert reponse.status_code == 201
    corps = reponse.json()
    assert corps["role"] == "CLIENT_EXPEDITEUR"
    assert corps["id_client_expediteur"] is not None
    assert "password" not in corps and "mot_de_passe_hash" not in corps


def test_inscription_email_en_double(anonyme):
    anonyme.post("/auth/register", json=INSCRIPTION)
    autre = INSCRIPTION | {"email": "SARA.TAZI@test.ma"}
    assert anonyme.post("/auth/register", json=autre).status_code == 409


def test_mot_de_passe_trop_court(anonyme):
    reponse = anonyme.post("/auth/register", json=INSCRIPTION | {"password": "court"})
    assert reponse.status_code == 422


def test_connexion_et_profil(expediteur):
    reponse = expediteur.get("/auth/me")
    assert reponse.status_code == 200
    assert reponse.json()["email"] == "sara.tazi@test.ma"


def test_identifiants_incorrects(anonyme, expediteur):
    faux_mdp = anonyme.post(
        "/auth/login", data={"username": "sara.tazi@test.ma", "password": "faux"}
    )
    inconnu = anonyme.post("/auth/login", data={"username": "inconnu@test.ma", "password": "faux"})
    assert faux_mdp.status_code == inconnu.status_code == 401
    assert faux_mdp.json() == inconnu.json()


def test_profil_sans_token(anonyme):
    reponse = anonyme.get("/auth/me")
    assert reponse.status_code == 401
    assert reponse.headers["www-authenticate"] == "Bearer"


def test_token_falsifie(anonyme):
    faux = jwt.encode(
        {"sub": "1", "role": "GESTIONNAIRE", "exp": datetime.now(UTC) + timedelta(minutes=5)},
        "k" * 40,
        algorithm=settings.jwt_algorithm,
    )
    reponse = anonyme.get("/auth/me", headers={"Authorization": f"Bearer {faux}"})
    assert reponse.status_code == 401


def test_token_expire(anonyme, expediteur):
    expire = jwt.encode(
        {"sub": "1", "role": "CLIENT_EXPEDITEUR", "exp": datetime.now(UTC) - timedelta(minutes=1)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    reponse = anonyme.get("/auth/me", headers={"Authorization": f"Bearer {expire}"})
    assert reponse.status_code == 401


def test_compte_desactive(expediteur, db):
    db.execute(update(Utilisateur).values(actif=False))
    db.commit()
    assert expediteur.get("/auth/me").status_code == 401
