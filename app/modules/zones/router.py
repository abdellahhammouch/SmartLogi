from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.openapi import error_responses
from app.core.pagination import Page, PageParams, page_params
from app.core.validation import IdPath
from app.modules.auth.dependencies import authenticated, gestionnaire_only
from app.modules.zones import mapper
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zones.service import ZoneService

router = APIRouter(prefix="/zones", tags=["Zones"])


def get_zone_service(db: Annotated[Session, Depends(get_db)]) -> ZoneService:
    return ZoneService(db)


ServiceDep = Annotated[ZoneService, Depends(get_zone_service)]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    dependencies=[gestionnaire_only],
    summary="Créer une zone",
    description="Crée une zone de livraison. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 409),
)
def create_zone(data: ZoneCreate, service: ServiceDep) -> ZoneResponse:
    return mapper.to_response(service.create(data))


@router.get(
    "",
    dependencies=[authenticated],
    summary="Lister les zones",
    description="Retourne une page de zones à tout utilisateur authentifié.",
    responses=error_responses(401),
)
def list_zones(
    service: ServiceDep, params: Annotated[PageParams, Depends(page_params)]
) -> Page[ZoneResponse]:
    zones, total = service.get_page(params)
    items = [mapper.to_response(zone) for zone in zones]
    return Page[ZoneResponse](items=items, total=total, page=params.page, size=params.size)


@router.get(
    "/{zone_id}",
    dependencies=[authenticated],
    summary="Lire une zone",
    description="Retourne une zone à tout utilisateur authentifié.",
    responses=error_responses(401, 404),
)
def get_zone(zone_id: IdPath, service: ServiceDep) -> ZoneResponse:
    return mapper.to_response(service.get(zone_id))


@router.patch(
    "/{zone_id}",
    dependencies=[gestionnaire_only],
    summary="Modifier une zone",
    description="Modifie partiellement une zone. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def update_zone(zone_id: IdPath, data: ZoneUpdate, service: ServiceDep) -> ZoneResponse:
    return mapper.to_response(service.update(zone_id, data))


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[gestionnaire_only],
    summary="Supprimer une zone",
    description="Supprime une zone non référencée. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def delete_zone(zone_id: IdPath, service: ServiceDep) -> None:
    service.delete(zone_id)
