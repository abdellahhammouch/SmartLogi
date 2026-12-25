from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate


def to_model(data: ZoneCreate) -> Zone:
    return Zone(nom=data.nom, code_postal=data.code_postal)


def to_response(zone: Zone) -> ZoneResponse:
    return ZoneResponse(id=zone.id, nom=zone.nom, code_postal=zone.code_postal)


def apply_update(zone: Zone, data: ZoneUpdate) -> None:
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in changes.items():
        setattr(zone, field, value)
