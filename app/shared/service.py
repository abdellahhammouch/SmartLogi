import logging
from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.pagination import PageParams
from app.shared.mapper import apply_update
from app.shared.models import PersonneMixin
from app.shared.repository import PersonneRepository
from app.shared.schemas import PersonneUpdate

logger = logging.getLogger(__name__)


class PersonneService[T: PersonneMixin]:
    label: str

    def __init__(self, db: Session, repository: PersonneRepository[T]) -> None:
        self.db = db
        self.repository = repository

    def get(self, personne_id: int) -> T:
        personne = self.repository.get_by_id(personne_id)
        if personne is None:
            raise NotFoundError(f"{self.label} {personne_id} introuvable")
        return personne

    def get_page(self, params: PageParams, q: str | None) -> tuple[Sequence[T], int]:
        items = self.repository.get_all(params.offset, params.size, q)
        return items, self.repository.count(q)

    def add(self, personne: T) -> T:
        self.repository.add(personne)
        self.db.commit()
        logger.info("%s créé : id=%s", self.label, personne.id)
        return personne

    def update(self, personne_id: int, data: PersonneUpdate) -> T:
        personne = self.get(personne_id)
        apply_update(personne, data)
        self.db.commit()
        logger.info("%s modifié : id=%s", self.label, personne_id)
        return personne

    def delete(self, personne_id: int) -> None:
        self.repository.delete(self.get(personne_id))
        self.db.commit()
        logger.info("%s supprimé : id=%s", self.label, personne_id)
