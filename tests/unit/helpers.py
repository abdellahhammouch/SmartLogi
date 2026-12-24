from datetime import UTC, datetime

from app.modules.auth.models import Utilisateur
from app.modules.auth.roles import RoleUtilisateur
from app.modules.colis.models import Colis
from app.modules.colis.statuts import PrioriteColis, StatutColis

DATE = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)

PERSONNE = {
    "nom": "Tazi",
    "prenom": "Sara",
    "email": "sara@test.ma",
    "telephone": "0661000001",
    "adresse": "12 rue Hassan II, Casablanca",
}


def un_colis(**changes) -> Colis:
    valeurs = {
        "id": 1,
        "numero_suivi": "SL-ABCDE12345",
        "description": "Documents",
        "poids": 1.5,
        "statut": StatutColis.CREE,
        "priorite": PrioriteColis.NORMALE,
        "ville_destination": "Casablanca",
        "preuve_livraison": None,
        "date_creation": DATE,
        "id_client_expediteur": 1,
        "id_destinataire": 1,
        "id_zone": 1,
        "id_livreur": None,
    } | changes
    return Colis(**valeurs)


def un_utilisateur(role: RoleUtilisateur, **changes) -> Utilisateur:
    valeurs = {
        "id": 10,
        "email": "compte@test.ma",
        "mot_de_passe_hash": "hash",
        "role": role,
        "actif": True,
        "date_creation": DATE,
        "id_livreur": None,
        "id_client_expediteur": None,
    } | changes
    return Utilisateur(**valeurs)


def compte_gestionnaire() -> Utilisateur:
    return un_utilisateur(RoleUtilisateur.GESTIONNAIRE)


def compte_livreur(id_livreur: int = 1) -> Utilisateur:
    return un_utilisateur(RoleUtilisateur.LIVREUR, id_livreur=id_livreur)


def compte_client(id_client: int = 1) -> Utilisateur:
    return un_utilisateur(RoleUtilisateur.CLIENT_EXPEDITEUR, id_client_expediteur=id_client)
