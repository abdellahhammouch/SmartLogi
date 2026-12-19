from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_api_key
from app.modules.colis import mapper
from app.modules.colis.schemas import (
    Affectation, ChangementStatut, ColisCreate, ColisResponse, ColisUpdate, HistoriqueResponse,
)
from app.modules.colis.service import ColisService
from app.core.pagination import Page, PageParams, page_params
from app.modules.colis.recherche import ColisFilters, colis_filters
from app.modules.colis.schemas import SuiviResponse




router = APIRouter(prefix="/colis", tags=["Colis"], dependencies=[Depends(require_api_key)])


def get_colis_service(db: Annotated[Session, Depends(get_db)]) -> ColisService:
    return ColisService(db)


ServiceDep = Annotated[ColisService, Depends(get_colis_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_colis(data: ColisCreate, service: ServiceDep) -> ColisResponse:
    return mapper.to_response(service.create(data))

@router.get("")
def list_colis(
    service: ServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    filters: Annotated[ColisFilters, Depends(colis_filters)],
) -> Page[ColisResponse]:
    colis, total = service.get_page(params, filters)
    items = [mapper.to_response(c) for c in colis]
    return Page[ColisResponse](items=items, total=total, page=params.page, size=params.size)

@router.get("/{colis_id}")
def get_colis(colis_id: int, service: ServiceDep) -> ColisResponse:
    return mapper.to_response(service.get(colis_id))


@router.patch("/{colis_id}")
def update_colis(colis_id: int, data: ColisUpdate, service: ServiceDep) -> ColisResponse:
    return mapper.to_response(service.update(colis_id, data))


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(colis_id: int, service: ServiceDep) -> None:
    service.delete(colis_id)


@router.post("/{colis_id}/affectation")
def assign_colis(colis_id: int, data: Affectation, service: ServiceDep) -> ColisResponse:
    return mapper.to_response(service.assign(colis_id, data))


@router.patch("/{colis_id}/statut")
def change_statut(colis_id: int, data: ChangementStatut, service: ServiceDep) -> ColisResponse:
    return mapper.to_response(service.change_status(colis_id, data))


@router.get("/{colis_id}/historique")
def get_historique(colis_id: int, service: ServiceDep) -> list[HistoriqueResponse]:
    return [mapper.to_historique(h) for h in service.get_historique(colis_id)]



suivi_router = APIRouter(prefix="/suivi", tags=["Suivi public"])

@suivi_router.get("/{numero_suivi}")
def suivre_colis(numero_suivi: str, service: ServiceDep) -> SuiviResponse:
    colis, historique = service.get_suivi(numero_suivi)
    return mapper.to_suivi(colis, historique)