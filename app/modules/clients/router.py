from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import Page, PageParams, page_params
from app.modules.auth.dependencies import gestionnaire_only
from app.modules.clients import mapper
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import ClientService

router = APIRouter(prefix="/clients", tags=["Clients"], dependencies=[gestionnaire_only])


def get_client_service(db: Annotated[Session, Depends(get_db)]) -> ClientService:
    return ClientService(db)


ServiceDep = Annotated[ClientService, Depends(get_client_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_client(data: ClientCreate, service: ServiceDep) -> ClientResponse:
    return mapper.to_response(service.create(data))


@router.get("")
def list_clients(
    service: ServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> Page[ClientResponse]:
    clients, total = service.get_page(params, q)
    items = [mapper.to_response(client) for client in clients]
    return Page[ClientResponse](items=items, total=total, page=params.page, size=params.size)


@router.get("/{client_id}")
def get_client(client_id: int, service: ServiceDep) -> ClientResponse:
    return mapper.to_response(service.get(client_id))


@router.patch("/{client_id}")
def update_client(client_id: int, data: ClientUpdate, service: ServiceDep) -> ClientResponse:
    return mapper.to_response(service.update(client_id, data))


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: int, service: ServiceDep) -> None:
    service.delete(client_id)
