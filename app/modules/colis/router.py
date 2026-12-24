from typing import Annotated

from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.openapi import error_responses
from app.core.pagination import Page, PageParams, page_params
from app.core.validation import IdPath
from app.modules.auth.dependencies import (
    CurrentUser,
    GestionnaireOuClient,
    GestionnaireOuLivreur,
    gestionnaire_only,
)
from app.modules.colis import mapper
from app.modules.colis.recherche import ColisFilters, colis_filters
from app.modules.colis.schemas import (
    Affectation,
    ChangementStatut,
    ColisCreate,
    ColisResponse,
    ColisUpdate,
    HistoriqueResponse,
    StatutPublicResponse,
)
from app.modules.colis.service import ColisService

router = APIRouter(prefix="/colis", tags=["Colis"])
public_router = APIRouter(prefix="/public/colis", tags=["Suivi public"])


def get_colis_service(db: Annotated[Session, Depends(get_db)]) -> ColisService:
    return ColisService(db)


ServiceDep = Annotated[ColisService, Depends(get_colis_service)]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Créer un colis",
    description=(
        "Crée un colis et son premier événement. Le gestionnaire précise le client; "
        "un client expéditeur crée uniquement pour lui-même et ses destinataires."
    ),
    responses=error_responses(401, 403, 404, 409),
)
def create_colis(
    data: ColisCreate, service: ServiceDep, user: GestionnaireOuClient
) -> ColisResponse:
    return mapper.to_response(service.create(data, user))


@router.get(
    "",
    summary="Lister les colis",
    description=(
        "Retourne une page filtrable. Les clients ne voient que leurs colis et les livreurs "
        "uniquement ceux qui leur sont affectés."
    ),
    responses=error_responses(401),
)
def list_colis(
    service: ServiceDep,
    user: CurrentUser,
    params: Annotated[PageParams, Depends(page_params)],
    filters: Annotated[ColisFilters, Depends(colis_filters)],
) -> Page[ColisResponse]:
    colis, total = service.get_page(params, filters, user)
    items = [mapper.to_response(c) for c in colis]
    return Page[ColisResponse](items=items, total=total, page=params.page, size=params.size)


@router.get(
    "/{colis_id}",
    summary="Lire un colis",
    description="Tout utilisateur authentifié peut lire un colis accessible selon son rôle.",
    responses=error_responses(401, 403, 404),
)
def get_colis(colis_id: IdPath, service: ServiceDep, user: CurrentUser) -> ColisResponse:
    return mapper.to_response(service.get_accessible(colis_id, user))


@router.patch(
    "/{colis_id}",
    dependencies=[gestionnaire_only],
    summary="Modifier un colis",
    description="Modifie un colis non livré. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def update_colis(colis_id: IdPath, data: ColisUpdate, service: ServiceDep) -> ColisResponse:
    return mapper.to_response(service.update(colis_id, data))


@router.delete(
    "/{colis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[gestionnaire_only],
    summary="Supprimer un colis",
    description="Supprime un colis. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def delete_colis(colis_id: IdPath, service: ServiceDep) -> None:
    service.delete(colis_id)


@router.post(
    "/{colis_id}/affectation",
    dependencies=[gestionnaire_only],
    summary="Affecter un livreur",
    description="Affecte un livreur de la même zone à un colis non livré. Réservé au gestionnaire.",
    responses=error_responses(401, 403, 404, 409),
)
def assign_colis(colis_id: IdPath, data: Affectation, service: ServiceDep) -> ColisResponse:
    return mapper.to_response(service.assign(colis_id, data))


@router.patch(
    "/{colis_id}/statut",
    summary="Changer le statut d'un colis",
    description=(
        "Applique une transition autorisée. Le livreur ne peut modifier que le statut "
        "d'un colis qui lui est affecté; la livraison exige une preuve."
    ),
    responses=error_responses(401, 403, 404, 409),
)
def change_statut(
    colis_id: IdPath, data: ChangementStatut, service: ServiceDep, user: GestionnaireOuLivreur
) -> ColisResponse:
    return mapper.to_response(service.change_status(colis_id, data, user))


@router.get(
    "/{colis_id}/historique",
    summary="Lire l'historique d'un colis",
    description=(
        "Retourne l'historique si le colis est accessible au client ou au livreur connecté."
    ),
    responses=error_responses(401, 403, 404),
)
def get_historique(
    colis_id: IdPath, service: ServiceDep, user: CurrentUser
) -> list[HistoriqueResponse]:
    return [mapper.to_historique(h) for h in service.get_historique(colis_id, user)]


@public_router.get(
    "/{identifiant}/statut",
    summary="Consulter le statut public",
    description=(
        "Recherche un colis par identifiant numérique ou numéro de suivi et retourne son statut."
    ),
    responses=error_responses(404),
)
def statut_public(
    identifiant: Annotated[str, Path(min_length=1, max_length=32)], service: ServiceDep
) -> StatutPublicResponse:
    colis, derniere_mise_a_jour = service.get_statut_public(identifiant)
    return mapper.to_statut_public(colis, derniere_mise_a_jour)
