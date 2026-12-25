from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.openapi import error_responses
from app.core.pagination import Page, PageParams, page_params
from app.core.validation import IdPath
from app.modules.auth.dependencies import GestionnaireOuClient, gestionnaire_only
from app.modules.destinataires import mapper
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataires.service import DestinataireService

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])


def get_destinataire_service(db: Annotated[Session, Depends(get_db)]) -> DestinataireService:
    return DestinataireService(db)


ServiceDep = Annotated[DestinataireService, Depends(get_destinataire_service)]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Créer un destinataire",
    description="Crée un destinataire; un client ne peut lire que ceux qu'il a créés.",
    responses=error_responses(401, 403, 409),
)
def create_destinataire(
    data: DestinataireCreate, service: ServiceDep, user: GestionnaireOuClient
) -> DestinataireResponse:
    return mapper.to_response(service.create(data, user))


@router.get(
    "",
    dependencies=[gestionnaire_only],
    summary="Lister les destinataires",
    description="Retourne une page de destinataires. Réservé au gestionnaire.",
    responses=error_responses(401, 403),
)
def list_destinataires(
    service: ServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> Page[DestinataireResponse]:
    found, total = service.get_page(params, q)
    items = [mapper.to_response(d) for d in found]
    return Page[DestinataireResponse](items=items, total=total, page=params.page, size=params.size)


@router.get(
    "/{destinataire_id}",
    summary="Lire un destinataire",
    description=(
        "Un gestionnaire peut lire tout destinataire; un client seulement celui qu'il a créé."
    ),
    responses=error_responses(401, 403, 404),
)
def get_destinataire(
    destinataire_id: IdPath, service: ServiceDep, user: GestionnaireOuClient
) -> DestinataireResponse:
    return mapper.to_response(service.get_for_user(destinataire_id, user))


@router.patch(
    "/{destinataire_id}",
    dependencies=[gestionnaire_only],
    summary="Modifier un destinataire",
    description="Modifie partiellement un destinataire. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404),
)
def update_destinataire(
    destinataire_id: IdPath, data: DestinataireUpdate, service: ServiceDep
) -> DestinataireResponse:
    return mapper.to_response(service.update(destinataire_id, data))


@router.delete(
    "/{destinataire_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[gestionnaire_only],
    summary="Supprimer un destinataire",
    description="Supprime un destinataire non utilisé par un colis. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def delete_destinataire(destinataire_id: IdPath, service: ServiceDep) -> None:
    service.delete(destinataire_id)
