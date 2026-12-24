import logging
from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import PageParams
from app.modules.livreurs import mapper
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate, LivreurUpdate
from app.modules.zones.service import ZoneService

logger = logging.getLogger(__name__)


class LivreurService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = LivreurRepository(db)
        self.zones = ZoneService(db)

    def get(self, livreur_id: int) -> Livreur:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundError(f"Livreur {livreur_id} introuvable")
        return livreur

    def get_page(
        self, params: PageParams, q: str | None, id_zone: int | None
    ) -> tuple[Sequence[Livreur], int]:
        items = self.repository.get_all(params.offset, params.size, q, id_zone)
        return items, self.repository.count(q, id_zone)

    def create(self, data: LivreurCreate) -> Livreur:
        self.zones.get(data.id_zone)
        self._check_telephone_free(data.telephone)
        livreur = self.repository.add(mapper.to_model(data))
        self.db.commit()
        logger.info("Livreur créé : id=%s", livreur.id)
        return livreur

    def update(self, livreur_id: int, data: LivreurUpdate) -> Livreur:
        livreur = self.get(livreur_id)
        if data.id_zone is not None:
            self.zones.get(data.id_zone)
        if data.telephone and data.telephone != livreur.telephone:
            self._check_telephone_free(data.telephone)
        mapper.apply_update(livreur, data)
        self.db.commit()
        logger.info("Livreur modifié : id=%s", livreur_id)
        return livreur

    def delete(self, livreur_id: int) -> None:
        self.repository.delete(self.get(livreur_id))
        self.db.commit()
        logger.info("Livreur supprimé : id=%s", livreur_id)

    def _check_telephone_free(self, telephone: str) -> None:
        if self.repository.get_by_telephone(telephone):
            raise ConflictError("Ce numéro de téléphone existe déjà")
