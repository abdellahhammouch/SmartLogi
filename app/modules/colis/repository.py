from collections.abc import Sequence

from sqlalchemy import Select, case, func, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.statuts import StatutColis
from app.modules.colis.recherche import ColisFilters, ColisSortBy, SortOrder
from app.modules.colis.statuts import PrioriteColis


PRIORITE_ORDRE = case(
    {PrioriteColis.BASSE: 1, PrioriteColis.NORMALE: 2, PrioriteColis.HAUTE: 3},
    value=Colis.priorite,
)
STATUT_ORDRE = case({s: i for i, s in enumerate(StatutColis)}, value=Colis.statut)

SORT_COLUMNS = {
    ColisSortBy.DATE_CREATION: Colis.date_creation,
    ColisSortBy.PRIORITE: PRIORITE_ORDRE,
    ColisSortBy.POIDS: Colis.poids,
    ColisSortBy.STATUT: STATUT_ORDRE,
    ColisSortBy.VILLE: Colis.ville_destination,
}



class ColisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def get_by_id(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def get_by_numero_suivi(self, numero_suivi: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.numero_suivi == numero_suivi))

    def exists_for_client_and_destinataire(self, client_id: int, destinataire_id: int) -> bool:
        stmt = (
            select(Colis.id)
            .where(
                Colis.id_client_expediteur == client_id,
                Colis.id_destinataire == destinataire_id,
            )
            .limit(1)
        )
        return self.db.scalar(stmt) is not None

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.flush()

    def add_historique(
        self, colis_id: int, statut: StatutColis, commentaire: str | None = None
    ) -> HistoriqueLivraison:
        entree = HistoriqueLivraison(id_colis=colis_id, statut=statut, commentaire=commentaire)
        self.db.add(entree)
        self.db.flush()
        return entree

    def get_historique(self, colis_id: int) -> Sequence[HistoriqueLivraison]:
        stmt = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.id_colis == colis_id)
            .order_by(HistoriqueLivraison.id)
        )
        return self.db.scalars(stmt).all()

    def search(self, filters: ColisFilters, offset: int, limit: int) -> Sequence[Colis]:
        column = SORT_COLUMNS[filters.sort_by]
        direction = column.desc() if filters.order == SortOrder.DESC else column.asc()
        stmt = self._filter(select(Colis), filters).order_by(direction, Colis.id)
        return self.db.scalars(stmt.offset(offset).limit(limit)).all()

    def count(self, filters: ColisFilters) -> int:
        stmt = self._filter(select(func.count()).select_from(Colis), filters)
        return self.db.scalar(stmt) or 0

    def _filter(self, stmt: Select, f: ColisFilters) -> Select:
        if f.q:
            stmt = stmt.where(or_(
                Colis.numero_suivi.icontains(f.q, autoescape=True),
                Colis.description.icontains(f.q, autoescape=True),
                Colis.ville_destination.icontains(f.q, autoescape=True),
            ))
        if f.statut is not None:
            stmt = stmt.where(Colis.statut == f.statut)
        if f.priorite is not None:
            stmt = stmt.where(Colis.priorite == f.priorite)
        if f.id_zone is not None:
            stmt = stmt.where(Colis.id_zone == f.id_zone)
        if f.ville:
            stmt = stmt.where(func.lower(Colis.ville_destination) == f.ville.lower())
        if f.id_livreur is not None:
            stmt = stmt.where(Colis.id_livreur == f.id_livreur)
        if f.id_client_expediteur is not None:
            stmt = stmt.where(Colis.id_client_expediteur == f.id_client_expediteur)
        return stmt
