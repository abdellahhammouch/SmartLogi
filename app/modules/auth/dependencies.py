from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import AuthenticationError, ForbiddenError
from app.core.tokens import decode_access_token
from app.modules.auth.models import Utilisateur
from app.modules.auth.repository import UtilisateurRepository
from app.modules.auth.roles import RoleUtilisateur
from app.modules.auth.service import AuthService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_auth_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    return AuthService(db)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> Utilisateur:
    payload = decode_access_token(token)
    try:
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError) as exc:
        raise AuthenticationError("Token invalide ou expiré") from exc
    utilisateur = UtilisateurRepository(db).get_by_id(user_id)
    if utilisateur is None or not utilisateur.actif:
        raise AuthenticationError("Compte introuvable ou désactivé")
    return utilisateur


def require_roles(*roles: RoleUtilisateur) -> Callable[..., Utilisateur]:
    def checker(user: Annotated[Utilisateur, Depends(get_current_user)]) -> Utilisateur:
        if user.role not in roles:
            raise ForbiddenError("Droits insuffisants")
        return user

    return checker


CurrentUser = Annotated[Utilisateur, Depends(get_current_user)]

authenticated = Depends(get_current_user)
gestionnaire_only = Depends(require_roles(RoleUtilisateur.GESTIONNAIRE))

GestionnaireOuClient = Annotated[
    Utilisateur,
    Depends(require_roles(RoleUtilisateur.GESTIONNAIRE, RoleUtilisateur.CLIENT_EXPEDITEUR)),
]
GestionnaireOuLivreur = Annotated[
    Utilisateur,
    Depends(require_roles(RoleUtilisateur.GESTIONNAIRE, RoleUtilisateur.LIVREUR)),
]
