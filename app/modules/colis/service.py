import logging
import re
from dataclasses import replace
from collections.abc import Sequence
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, ForbiddenError, NotFoundError
from app.modules.clients.service import ClientService
from app.modules.auth.models import Utilisateur
from app.modules.auth.roles import RoleUtilisateur
from app.modules.colis import mapper
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import Affectation, ChangementStatut, ColisCreate, ColisUpdate
from app.modules.colis.statuts import StatutColis, transition_valide
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService
from app.core.pagination import PageParams
from app.modules.colis.recherche import ColisFilters


logger = logging.getLogger(__name__)


class ColisService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = ColisRepository(db)
        self.zones = ZoneService(db)
        self.clients = ClientService(db)
        self.destinataires = DestinataireService(db)
        self.livreurs = LivreurService(db)

    def get(self, colis_id: int) -> Colis:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundError(f"Colis {colis_id} introuvable")
        return colis

    def get_accessible(self, colis_id: int, user: Utilisateur) -> Colis:
        colis = self.get(colis_id)
        if user.role == RoleUtilisateur.LIVREUR:
            autorise = user.id_livreur is not None and colis.id_livreur == user.id_livreur
        elif user.role == RoleUtilisateur.CLIENT_EXPEDITEUR:
            autorise = (
                user.id_client_expediteur is not None
                and colis.id_client_expediteur == user.id_client_expediteur
            )
        else:
            autorise = True
        if not autorise:
            raise ForbiddenError("Ce colis ne vous est pas accessible")
        return colis

    def get_historique(
        self, colis_id: int, user: Utilisateur
    ) -> Sequence[HistoriqueLivraison]:
        self.get_accessible(colis_id, user)
        return self.repository.get_historique(colis_id)

    def create(self, data: ColisCreate, user: Utilisateur) -> Colis:
        client_id = self._resolve_client_id(data, user)
        self.clients.get(client_id)
        self.destinataires.get_for_user(data.id_destinataire, user)
        self.zones.get(data.id_zone)
        colis = self.repository.add(mapper.to_model(data, client_id))
        self.repository.add_historique(colis.id, StatutColis.CREE, "Colis créé")
        self.db.commit()
        logger.info("Colis créé : id=%s numero=%s", colis.id, colis.numero_suivi)
        return colis

    def update(self, colis_id: int, data: ColisUpdate) -> Colis:
        colis = self.get(colis_id)
        self._ensure_not_delivered(colis)
        if data.id_destinataire is not None:
            self.destinataires.get(data.id_destinataire)
        if data.id_zone is not None and data.id_zone != colis.id_zone:
            self.zones.get(data.id_zone)
            if colis.id_livreur is not None:
                colis.id_livreur = None
                logger.warning("Colis %s : livreur retiré (changement de zone)", colis_id)
        mapper.apply_update(colis, data)
        self.db.commit()
        logger.info("Colis modifié : id=%s", colis_id)
        return colis

    def assign(self, colis_id: int, data: Affectation) -> Colis:
        colis = self.get(colis_id)
        self._ensure_not_delivered(colis)
        livreur = self.livreurs.get(data.id_livreur)
        if livreur.id_zone != colis.id_zone:
            raise BusinessRuleError("Le livreur n'appartient pas à la zone du colis")
        colis.id_livreur = livreur.id
        self.db.commit()
        logger.info("Colis %s affecté au livreur %s", colis_id, livreur.id)
        return colis

    def change_status(
        self, colis_id: int, data: ChangementStatut, user: Utilisateur
    ) -> Colis:
        colis = self.get_accessible(colis_id, user)
        if not transition_valide(colis.statut, data.statut):
            raise ConflictError(
                f"Transition interdite : {colis.statut.value} -> {data.statut.value}"
            )
        if data.statut == StatutColis.EN_TRANSIT and colis.id_livreur is None:
            raise BusinessRuleError("Affectez un livreur avant de mettre le colis en transit")
        if data.statut == StatutColis.LIVRE:
            if not data.preuve_livraison:
                raise BusinessRuleError("Une preuve de livraison est obligatoire")
            colis.preuve_livraison = data.preuve_livraison
        colis.statut = data.statut
        self.repository.add_historique(colis.id, data.statut, data.commentaire)
        self.db.commit()
        logger.info("Colis %s -> %s", colis_id, data.statut.value)
        return colis

    def delete(self, colis_id: int) -> None:
        self.repository.delete(self.get(colis_id))
        self.db.commit()
        logger.info("Colis supprimé : id=%s", colis_id)

    def _ensure_not_delivered(self, colis: Colis) -> None:
        if colis.statut == StatutColis.LIVRE:
            raise ConflictError("Un colis livré ne peut plus être modifié")

    def get_page(
        self, params: PageParams, filters: ColisFilters, user: Utilisateur
    ) -> tuple[Sequence[Colis], int]:
        filters = self._scope_filters(filters, user)
        items = self.repository.search(filters, params.offset, params.size)
        return items, self.repository.count(filters)

    def _scope_filters(self, filters: ColisFilters, user: Utilisateur) -> ColisFilters:
        if user.role == RoleUtilisateur.LIVREUR:
            return replace(filters, id_livreur=user.id_livreur)
        if user.role == RoleUtilisateur.CLIENT_EXPEDITEUR:
            return replace(filters, id_client_expediteur=user.id_client_expediteur)
        return filters

    def _resolve_client_id(self, data: ColisCreate, user: Utilisateur) -> int:
        if user.role == RoleUtilisateur.CLIENT_EXPEDITEUR:
            if user.id_client_expediteur is None or data.id_client_expediteur not in (
                None, user.id_client_expediteur
            ):
                raise ForbiddenError("Vous ne pouvez créer un colis que pour vous-même")
            return user.id_client_expediteur
        if data.id_client_expediteur is None:
            raise BusinessRuleError("id_client_expediteur est obligatoire")
        return data.id_client_expediteur

    def get_statut_public(self, identifiant: str) -> tuple[Colis, datetime]:
        identifiant = identifiant.strip()
        if re.fullmatch(r"[0-9]{1,9}", identifiant):
            colis = self.repository.get_by_id(int(identifiant))
        else:
            colis = self.repository.get_by_numero_suivi(identifiant.upper())
        if colis is None:
            raise NotFoundError("Colis introuvable")
        historique = self.repository.get_historique(colis.id)
        derniere_mise_a_jour = historique[-1].date_changement if historique else colis.date_creation
        return colis, derniere_mise_a_jour
