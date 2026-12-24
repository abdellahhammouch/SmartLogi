import logging
from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import PageParams
from app.modules.zones import mapper
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate

logger = logging.getLogger(__name__)


class ZoneService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = ZoneRepository(db)

    def get(self, zone_id: int) -> Zone:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundError(f"Zone {zone_id} introuvable")
        return zone

    def create(self, data: ZoneCreate) -> Zone:
        self._check_code_postal_free(data.code_postal)
        zone = self.repository.add(mapper.to_model(data))
        self.db.commit()
        logger.info("Zone créée : id=%s", zone.id)
        return zone

    def update(self, zone_id: int, data: ZoneUpdate) -> Zone:
        zone = self.get(zone_id)
        if data.code_postal and data.code_postal != zone.code_postal:
            self._check_code_postal_free(data.code_postal)
        mapper.apply_update(zone, data)
        self.db.commit()
        logger.info("Zone modifiée : id=%s", zone_id)
        return zone

    def delete(self, zone_id: int) -> None:
        self.repository.delete(self.get(zone_id))
        self.db.commit()
        logger.info("Zone supprimée : id=%s", zone_id)

    def _check_code_postal_free(self, code_postal: str) -> None:
        if self.repository.get_by_code_postal(code_postal):
            raise ConflictError(f"Le code postal {code_postal} existe déjà")

    def get_page(self, params: PageParams) -> tuple[Sequence[Zone], int]:
        zones = self.repository.get_all(params.offset, params.size)
        return zones, self.repository.count()
