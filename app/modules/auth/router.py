from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.openapi import error_responses
from app.modules.auth import mapper
from app.modules.auth.dependencies import get_auth_service, get_current_user
from app.modules.auth.models import Utilisateur
from app.modules.auth.schemas import RegisterRequest, TokenResponse, UtilisateurResponse
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentification"])


ServiceDep = Annotated[AuthService, Depends(get_auth_service)]


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Créer un compte client",
    description="Inscrit un client expéditeur et crée son compte d'accès.",
    responses=error_responses(409),
)
def register(data: RegisterRequest, service: ServiceDep) -> UtilisateurResponse:
    return mapper.to_response(service.register(data))


@router.post(
    "/login",
    summary="Se connecter",
    description="Échange l'email et le mot de passe contre un jeton d'accès.",
    responses=error_responses(401),
)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], service: ServiceDep
) -> TokenResponse:
    return TokenResponse(access_token=service.login(form.username, form.password))


@router.get(
    "/me",
    summary="Lire mon profil",
    description="Retourne le profil du compte authentifié.",
    responses=error_responses(401),
)
def me(user: Annotated[Utilisateur, Depends(get_current_user)]) -> UtilisateurResponse:
    return mapper.to_response(user)
