from enum import StrEnum


class StatutColis(StrEnum):
    CREE = "cree"
    COLLECTE = "collecte"
    EN_STOCK = "en_stock"
    EN_TRANSIT = "en_transit"
    LIVRE = "livre"


class PrioriteColis(StrEnum):
    BASSE = "basse"
    NORMALE = "normale"
    HAUTE = "haute"


TRANSITIONS: dict[StatutColis, StatutColis] = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
}


def transition_valide(actuel: StatutColis, nouveau: StatutColis) -> bool:
    return TRANSITIONS.get(actuel) == nouveau
