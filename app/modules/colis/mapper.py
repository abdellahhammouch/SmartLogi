from datetime import datetime

from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.schemas import (
    ColisCreate,
    ColisResponse,
    ColisUpdate,
    HistoriqueResponse,
    StatutPublicResponse,
)


def to_model(data: ColisCreate, id_client_expediteur: int) -> Colis:
    return Colis(
        description=data.description,
        poids=data.poids,
        priorite=data.priorite,
        ville_destination=data.ville_destination,
        id_client_expediteur=id_client_expediteur,
        id_destinataire=data.id_destinataire,
        id_zone=data.id_zone,
    )


def to_response(c: Colis) -> ColisResponse:
    return ColisResponse(
        id=c.id,
        numero_suivi=c.numero_suivi,
        description=c.description,
        poids=c.poids,
        statut=c.statut,
        priorite=c.priorite,
        ville_destination=c.ville_destination,
        preuve_livraison=c.preuve_livraison,
        date_creation=c.date_creation,
        id_client_expediteur=c.id_client_expediteur,
        id_destinataire=c.id_destinataire,
        id_zone=c.id_zone,
        id_livreur=c.id_livreur,
    )


def to_historique(h: HistoriqueLivraison) -> HistoriqueResponse:
    return HistoriqueResponse(
        statut=h.statut, date_changement=h.date_changement, commentaire=h.commentaire
    )


def to_statut_public(colis: Colis, derniere_mise_a_jour: datetime) -> StatutPublicResponse:
    return StatutPublicResponse(
        statut=colis.statut,
        derniere_mise_a_jour=derniere_mise_a_jour,
        ville_destination=colis.ville_destination,
    )


def apply_update(colis: Colis, data: ColisUpdate) -> None:
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(colis, field, value)
