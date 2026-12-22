from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth import mapper
from app.modules.auth.schemas import RegisterRequest, UtilisateurResponse, TokenResponse
from app.modules.auth.service import AuthService
from fastapi.security import OAuth2PasswordRequestForm
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import Utilisateur


router = APIRouter(prefix="/auth", tags=["Authentification"])


def get_auth_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    return AuthService(db)


ServiceDep = Annotated[AuthService, Depends(get_auth_service)]


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, service: ServiceDep) -> UtilisateurResponse:
    return mapper.to_response(service.register(data))

@router.post("/login")
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], service: ServiceDep
) -> TokenResponse:
    return TokenResponse(access_token=service.login(form.username, form.password))


@router.get("/me")
def me(user: Annotated[Utilisateur, Depends(get_current_user)]) -> UtilisateurResponse:
    return mapper.to_response(user)