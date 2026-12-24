from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import Page, PageParams, page_params
from app.modules.auth.dependencies import authenticated, gestionnaire_only
from app.modules.zones import mapper
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zones.service import ZoneService

router = APIRouter(prefix="/zones", tags=["Zones"])


def get_zone_service(db: Annotated[Session, Depends(get_db)]) -> ZoneService:
    return ZoneService(db)


ServiceDep = Annotated[ZoneService, Depends(get_zone_service)]


@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[gestionnaire_only])
def create_zone(data: ZoneCreate, service: ServiceDep) -> ZoneResponse:
    return mapper.to_response(service.create(data))


@router.get("", dependencies=[authenticated])
def list_zones(
    service: ServiceDep, params: Annotated[PageParams, Depends(page_params)]
) -> Page[ZoneResponse]:
    zones, total = service.get_page(params)
    items = [mapper.to_response(zone) for zone in zones]
    return Page[ZoneResponse](items=items, total=total, page=params.page, size=params.size)


@router.get("/{zone_id}", dependencies=[authenticated])
def get_zone(zone_id: int, service: ServiceDep) -> ZoneResponse:
    return mapper.to_response(service.get(zone_id))


@router.patch("/{zone_id}", dependencies=[gestionnaire_only])
def update_zone(zone_id: int, data: ZoneUpdate, service: ServiceDep) -> ZoneResponse:
    return mapper.to_response(service.update(zone_id, data))


@router.delete(
    "/{zone_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[gestionnaire_only]
)
def delete_zone(zone_id: int, service: ServiceDep) -> None:
    service.delete(zone_id)
