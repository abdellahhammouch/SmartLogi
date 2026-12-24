from collections.abc import Sequence

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.shared.models import PersonneMixin


class PersonneRepository[T: PersonneMixin]:
    model: type[T]

    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, personne: T) -> T:
        self.db.add(personne)
        self.db.flush()
        return personne

    def get_by_id(self, personne_id: int) -> T | None:
        return self.db.get(self.model, personne_id)

    def get_by_email(self, email: str) -> T | None:
        return self.db.scalar(select(self.model).where(self.model.email == email).limit(1))

    def get_all(self, offset: int, limit: int, q: str | None) -> Sequence[T]:
        stmt = self._filter(select(self.model), q).order_by(self.model.id)
        return self.db.scalars(stmt.offset(offset).limit(limit)).all()

    def count(self, q: str | None) -> int:
        stmt = self._filter(select(func.count()).select_from(self.model), q)
        return self.db.scalar(stmt) or 0

    def delete(self, personne: T) -> None:
        self.db.delete(personne)
        self.db.flush()

    def _filter(self, stmt: Select, q: str | None) -> Select:
        if not q:
            return stmt
        m = self.model
        columns = (m.nom, m.prenom, m.email, m.telephone)
        return stmt.where(or_(*(c.icontains(q, autoescape=True) for c in columns)))
