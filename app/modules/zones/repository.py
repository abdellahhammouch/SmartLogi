from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone


class ZoneRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()
        return zone

    def get_by_id(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        stmt = select(Zone).where(Zone.code_postal == code_postal)
        return self.db.scalar(stmt)

    def get_all(self, offset: int, limit: int) -> Sequence[Zone]:
        stmt = select(Zone).order_by(Zone.id).offset(offset).limit(limit)
        return self.db.scalars(stmt).all()

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.flush()

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Zone)) or 0
