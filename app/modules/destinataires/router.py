from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import Page, PageParams, page_params
from app.core.security import require_api_key
from app.modules.destinataires import mapper
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataires.service import DestinataireService

router = APIRouter(
    prefix="/destinataires", tags=["Destinataires"], dependencies=[Depends(require_api_key)]
)


def get_destinataire_service(db: Annotated[Session, Depends(get_db)]) -> DestinataireService:
    return DestinataireService(db)


ServiceDep = Annotated[DestinataireService, Depends(get_destinataire_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_destinataire(data: DestinataireCreate, service: ServiceDep) -> DestinataireResponse:
    return mapper.to_response(service.create(data))


@router.get("")
def list_destinataires(
    service: ServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> Page[DestinataireResponse]:
    found, total = service.get_page(params, q)
    items = [mapper.to_response(d) for d in found]
    return Page[DestinataireResponse](items=items, total=total, page=params.page, size=params.size)


@router.get("/{destinataire_id}")
def get_destinataire(destinataire_id: int, service: ServiceDep) -> DestinataireResponse:
    return mapper.to_response(service.get(destinataire_id))


@router.patch("/{destinataire_id}")
def update_destinataire(
    destinataire_id: int, data: DestinataireUpdate, service: ServiceDep
) -> DestinataireResponse:
    return mapper.to_response(service.update(destinataire_id, data))


@router.delete("/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destinataire(destinataire_id: int, service: ServiceDep) -> None:
    service.delete(destinataire_id)