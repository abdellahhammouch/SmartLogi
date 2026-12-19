from collections.abc import Sequence

from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.schemas import (
    ColisCreate, ColisResponse, ColisUpdate, EtapeSuivi, HistoriqueResponse, SuiviResponse,
)


def to_model(data: ColisCreate) -> Colis:
    return Colis(
        description=data.description, poids=data.poids, priorite=data.priorite,
        ville_destination=data.ville_destination,
        id_client_expediteur=data.id_client_expediteur,
        id_destinataire=data.id_destinataire, id_zone=data.id_zone,
    )


def to_response(c: Colis) -> ColisResponse:
    return ColisResponse(
        id=c.id, numero_suivi=c.numero_suivi, description=c.description, poids=c.poids,
        statut=c.statut, priorite=c.priorite, ville_destination=c.ville_destination,
        preuve_livraison=c.preuve_livraison, date_creation=c.date_creation,
        id_client_expediteur=c.id_client_expediteur, id_destinataire=c.id_destinataire,
        id_zone=c.id_zone, id_livreur=c.id_livreur,
    )


def to_historique(h: HistoriqueLivraison) -> HistoriqueResponse:
    return HistoriqueResponse(
        statut=h.statut, date_changement=h.date_changement, commentaire=h.commentaire
    )


def to_suivi(colis: Colis, historique: Sequence[HistoriqueLivraison]) -> SuiviResponse:
    etapes = [EtapeSuivi(statut=h.statut, date_changement=h.date_changement) for h in historique]
    return SuiviResponse(
        numero_suivi=colis.numero_suivi, statut=colis.statut,
        ville_destination=colis.ville_destination, historique=etapes,
    )


def apply_update(colis: Colis, data: ColisUpdate) -> None:
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(colis, field, value)