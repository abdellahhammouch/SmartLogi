from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated

from fastapi import Query

from app.core.validation import IdQuery
from app.modules.colis.statuts import PrioriteColis, StatutColis


class ColisSortBy(StrEnum):
    DATE_CREATION = "date_creation"
    PRIORITE = "priorite"
    POIDS = "poids"
    STATUT = "statut"
    VILLE = "ville_destination"


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"


@dataclass(frozen=True)
class ColisFilters:
    q: str | None = None
    statut: StatutColis | None = None
    priorite: PrioriteColis | None = None
    id_zone: int | None = None
    ville: str | None = None
    id_livreur: int | None = None
    id_client_expediteur: int | None = None
    sort_by: ColisSortBy = ColisSortBy.DATE_CREATION
    order: SortOrder = SortOrder.DESC


def colis_filters(
    q: Annotated[str | None, Query(max_length=100)] = None,
    statut: StatutColis | None = None,
    priorite: PrioriteColis | None = None,
    id_zone: IdQuery = None,
    ville: Annotated[str | None, Query(max_length=100)] = None,
    id_livreur: IdQuery = None,
    id_client_expediteur: IdQuery = None,
    sort_by: ColisSortBy = ColisSortBy.DATE_CREATION,
    order: SortOrder = SortOrder.DESC,
) -> ColisFilters:
    return ColisFilters(
        q=q,
        statut=statut,
        priorite=priorite,
        id_zone=id_zone,
        ville=ville,
        id_livreur=id_livreur,
        id_client_expediteur=id_client_expediteur,
        sort_by=sort_by,
        order=order,
    )
