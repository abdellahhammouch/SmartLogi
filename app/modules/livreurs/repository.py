from collections.abc import Sequence

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.modules.livreurs.models import Livreur


class LivreurRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        return self.db.get(Livreur, livreur_id)

    def get_by_telephone(self, telephone: str) -> Livreur | None:
        return self.db.scalar(select(Livreur).where(Livreur.telephone == telephone))

    def get_all(
        self, offset: int, limit: int, q: str | None, id_zone: int | None
    ) -> Sequence[Livreur]:
        stmt = self._filter(select(Livreur), q, id_zone)
        return self.db.scalars(stmt.order_by(Livreur.id).offset(offset).limit(limit)).all()

    def count(self, q: str | None, id_zone: int | None) -> int:
        stmt = self._filter(select(func.count()).select_from(Livreur), q, id_zone)
        return self.db.scalar(stmt) or 0

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.flush()

    def _filter(self, stmt: Select, q: str | None, id_zone: int | None) -> Select:
        if q:
            columns = (Livreur.nom, Livreur.prenom, Livreur.telephone)
            stmt = stmt.where(or_(*(c.icontains(q, autoescape=True) for c in columns)))
        if id_zone is not None:
            stmt = stmt.where(Livreur.id_zone == id_zone)
        return stmt
