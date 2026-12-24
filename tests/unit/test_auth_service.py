from unittest.mock import create_autospec

import pytest

from app.core.config import settings
from app.core.exceptions import AuthenticationError, ConflictError
from app.core.passwords import hash_password, verify_password
from app.core.tokens import decode_access_token
from app.modules.auth.models import Utilisateur
from app.modules.auth.repository import UtilisateurRepository
from app.modules.auth.roles import RoleUtilisateur
from app.modules.auth.schemas import CompteLivreurCreate, RegisterRequest
from app.modules.auth.service import AuthService
from app.modules.clients.repository import ClientRepository
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.service import LivreurService
from tests.unit.helpers import PERSONNE, un_utilisateur

MOT_DE_PASSE = "MotDePasse123!"
HASH = hash_password(MOT_DE_PASSE)


def _avec_id_3(client):
    client.id = 3
    return client


@pytest.fixture
def service(db):
    service = AuthService(db)
    service.repository = create_autospec(UtilisateurRepository, instance=True)
    service.clients = create_autospec(ClientRepository, instance=True)
    service.livreurs = create_autospec(LivreurService, instance=True)
    service.repository.get_by_email.return_value = None
    service.repository.get_by_livreur_id.return_value = None
    service.repository.exists_with_role.return_value = False
    service.repository.add.side_effect = lambda utilisateur: utilisateur
    service.clients.get_by_email.return_value = None
    service.clients.add.side_effect = _avec_id_3
    return service


# --- inscription ---


def test_inscription_cree_le_profil_et_le_compte(service, db):
    utilisateur = service.register(RegisterRequest(**PERSONNE, password=MOT_DE_PASSE))
    assert utilisateur.role == RoleUtilisateur.CLIENT_EXPEDITEUR
    assert utilisateur.id_client_expediteur == 3
    assert utilisateur.mot_de_passe_hash != MOT_DE_PASSE
    assert verify_password(MOT_DE_PASSE, utilisateur.mot_de_passe_hash)
    db.commit.assert_called_once()


def test_inscription_refusee_si_le_compte_existe(service, db):
    service.repository.get_by_email.return_value = un_utilisateur(RoleUtilisateur.LIVREUR)
    with pytest.raises(ConflictError):
        service.register(RegisterRequest(**PERSONNE, password=MOT_DE_PASSE))
    service.clients.add.assert_not_called()
    db.commit.assert_not_called()


def test_inscription_refusee_si_le_profil_client_existe(service):
    service.clients.get_by_email.return_value = object()
    with pytest.raises(ConflictError):
        service.register(RegisterRequest(**PERSONNE, password=MOT_DE_PASSE))


# --- connexion ---


def test_connexion_reussie(service):
    utilisateur = un_utilisateur(
        RoleUtilisateur.LIVREUR, id=12, mot_de_passe_hash=HASH, id_livreur=1
    )
    service.repository.get_by_email.return_value = utilisateur
    token = service.login("  Sara@Test.ma ", MOT_DE_PASSE)
    service.repository.get_by_email.assert_called_once_with("sara@test.ma")
    payload = decode_access_token(token)
    assert payload["sub"] == "12"
    assert payload["role"] == "LIVREUR"


def test_connexion_avec_un_mauvais_mot_de_passe(service):
    service.repository.get_by_email.return_value = un_utilisateur(
        RoleUtilisateur.GESTIONNAIRE, mot_de_passe_hash=HASH
    )
    with pytest.raises(AuthenticationError):
        service.login("compte@test.ma", "mauvais-mot-de-passe")


def test_connexion_avec_un_email_inconnu(service):
    with pytest.raises(AuthenticationError):
        service.login("inconnu@test.ma", MOT_DE_PASSE)


def test_connexion_d_un_compte_desactive(service):
    service.repository.get_by_email.return_value = un_utilisateur(
        RoleUtilisateur.GESTIONNAIRE, mot_de_passe_hash=HASH, actif=False
    )
    with pytest.raises(AuthenticationError):
        service.login("compte@test.ma", MOT_DE_PASSE)


# --- premier gestionnaire ---


def configurer(monkeypatch, email="gestionnaire@test.ma", mot_de_passe=MOT_DE_PASSE):
    monkeypatch.setattr(settings, "first_gestionnaire_email", email)
    monkeypatch.setattr(settings, "first_gestionnaire_password", mot_de_passe)


def test_premier_gestionnaire_cree(service, db, monkeypatch):
    configurer(monkeypatch)
    service.ensure_first_gestionnaire()
    cree = service.repository.add.call_args.args[0]
    assert isinstance(cree, Utilisateur)
    assert cree.role == RoleUtilisateur.GESTIONNAIRE
    assert cree.email == "gestionnaire@test.ma"
    db.commit.assert_called_once()


@pytest.mark.parametrize(
    ("email", "mot_de_passe"),
    [("", MOT_DE_PASSE), ("gestionnaire@test.ma", ""), ("gestionnaire@test.ma", "court")],
)
def test_premier_gestionnaire_ignore_une_configuration_incomplete(
    service, monkeypatch, email, mot_de_passe
):
    configurer(monkeypatch, email, mot_de_passe)
    service.ensure_first_gestionnaire()
    service.repository.add.assert_not_called()


def test_premier_gestionnaire_pas_cree_deux_fois(service, monkeypatch):
    configurer(monkeypatch)
    service.repository.exists_with_role.return_value = True
    service.ensure_first_gestionnaire()
    service.repository.add.assert_not_called()


# --- compte livreur ---

COMPTE = CompteLivreurCreate(email="Ahmed@Test.ma", password=MOT_DE_PASSE)


def test_creation_du_compte_livreur(service, db):
    service.livreurs.get.return_value = Livreur(id=5, id_zone=1)
    utilisateur = service.create_livreur_account(5, COMPTE)
    assert utilisateur.role == RoleUtilisateur.LIVREUR
    assert utilisateur.id_livreur == 5
    assert utilisateur.email == "ahmed@test.ma"
    db.commit.assert_called_once()


def test_un_livreur_n_a_qu_un_compte(service):
    service.livreurs.get.return_value = Livreur(id=5, id_zone=1)
    service.repository.get_by_livreur_id.return_value = object()
    with pytest.raises(ConflictError):
        service.create_livreur_account(5, COMPTE)


def test_email_deja_pris_pour_un_compte_livreur(service):
    service.livreurs.get.return_value = Livreur(id=5, id_zone=1)
    service.repository.get_by_email.return_value = object()
    with pytest.raises(ConflictError):
        service.create_livreur_account(5, COMPTE)
