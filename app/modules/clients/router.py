from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.openapi import error_responses
from app.core.pagination import Page, PageParams, page_params
from app.core.validation import IdPath
from app.modules.auth.dependencies import gestionnaire_only
from app.modules.clients import mapper
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import ClientService

router = APIRouter(prefix="/clients", tags=["Clients"], dependencies=[gestionnaire_only])


def get_client_service(db: Annotated[Session, Depends(get_db)]) -> ClientService:
    return ClientService(db)


ServiceDep = Annotated[ClientService, Depends(get_client_service)]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Créer un client",
    description="Crée un profil client expéditeur. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 409),
)
def create_client(data: ClientCreate, service: ServiceDep) -> ClientResponse:
    return mapper.to_response(service.create(data))


@router.get(
    "",
    summary="Lister les clients",
    description="Retourne une page de clients expéditeurs. Réservé au gestionnaire.",
    responses=error_responses(401, 403),
)
def list_clients(
    service: ServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> Page[ClientResponse]:
    clients, total = service.get_page(params, q)
    items = [mapper.to_response(client) for client in clients]
    return Page[ClientResponse](items=items, total=total, page=params.page, size=params.size)


@router.get(
    "/{client_id}",
    summary="Lire un client",
    description="Retourne un profil client expéditeur. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404),
)
def get_client(client_id: IdPath, service: ServiceDep) -> ClientResponse:
    return mapper.to_response(service.get(client_id))


@router.patch(
    "/{client_id}",
    summary="Modifier un client",
    description="Modifie partiellement un profil client. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def update_client(client_id: IdPath, data: ClientUpdate, service: ServiceDep) -> ClientResponse:
    return mapper.to_response(service.update(client_id, data))


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un client",
    description="Supprime un client non référencé par des colis. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def delete_client(client_id: IdPath, service: ServiceDep) -> None:
    service.delete(client_id)
