from app.modules.auth.models import Utilisateur
from app.modules.auth.schemas import UtilisateurResponse


def to_response(u: Utilisateur) -> UtilisateurResponse:
    return UtilisateurResponse(
        id=u.id,
        email=u.email,
        role=u.role,
        actif=u.actif,
        date_creation=u.date_creation,
        id_livreur=u.id_livreur,
        id_client_expediteur=u.id_client_expediteur,
    )
