from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.openapi import error_responses
from app.core.pagination import Page, PageParams, page_params
from app.core.validation import IdPath, IdQuery
from app.modules.auth import mapper as auth_mapper
from app.modules.auth.dependencies import gestionnaire_only, get_auth_service
from app.modules.auth.schemas import CompteLivreurCreate, UtilisateurResponse
from app.modules.auth.service import AuthService
from app.modules.livreurs import mapper
from app.modules.livreurs.schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from app.modules.livreurs.service import LivreurService

router = APIRouter(prefix="/livreurs", tags=["Livreurs"], dependencies=[gestionnaire_only])


def get_livreur_service(db: Annotated[Session, Depends(get_db)]) -> LivreurService:
    return LivreurService(db)


ServiceDep = Annotated[LivreurService, Depends(get_livreur_service)]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Créer un livreur",
    description="Crée un livreur dans une zone existante. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def create_livreur(data: LivreurCreate, service: ServiceDep) -> LivreurResponse:
    return mapper.to_response(service.create(data))


@router.get(
    "",
    summary="Lister les livreurs",
    description=(
        "Retourne une page de livreurs, filtrée facultativement par zone. Réservé au gestionnaire."
    ),
    responses=error_responses(401, 403),
)
def list_livreurs(
    service: ServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    q: Annotated[str | None, Query(max_length=100)] = None,
    id_zone: IdQuery = None,
) -> Page[LivreurResponse]:
    livreurs, total = service.get_page(params, q, id_zone)
    items = [mapper.to_response(livreur) for livreur in livreurs]
    return Page[LivreurResponse](items=items, total=total, page=params.page, size=params.size)


@router.get(
    "/{livreur_id}",
    summary="Lire un livreur",
    description="Retourne la fiche d'un livreur. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404),
)
def get_livreur(livreur_id: IdPath, service: ServiceDep) -> LivreurResponse:
    return mapper.to_response(service.get(livreur_id))


@router.patch(
    "/{livreur_id}",
    summary="Modifier un livreur",
    description="Modifie la fiche d'un livreur et vérifie sa zone. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def update_livreur(livreur_id: IdPath, data: LivreurUpdate, service: ServiceDep) -> LivreurResponse:
    return mapper.to_response(service.update(livreur_id, data))


@router.delete(
    "/{livreur_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un livreur",
    description="Supprime un livreur non associé à des colis. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def delete_livreur(livreur_id: IdPath, service: ServiceDep) -> None:
    service.delete(livreur_id)


@router.post(
    "/{livreur_id}/compte",
    status_code=status.HTTP_201_CREATED,
    dependencies=[gestionnaire_only],
    summary="Créer le compte d'un livreur",
    description="Associe un compte de connexion au livreur. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def create_livreur_account(
    livreur_id: IdPath,
    data: CompteLivreurCreate,
    auth: Annotated[AuthService, Depends(get_auth_service)],
) -> UtilisateurResponse:
    return auth_mapper.to_response(auth.create_livreur_account(livreur_id, data))
