from datetime import UTC, datetime
from unittest.mock import create_autospec

import pytest

from app.core.exceptions import BusinessRuleError, ConflictError, ForbiddenError, NotFoundError
from app.core.pagination import PageParams
from app.modules.clients.service import ClientService
from app.modules.colis.models import HistoriqueLivraison
from app.modules.colis.recherche import ColisFilters
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import Affectation, ChangementStatut, ColisCreate, ColisUpdate
from app.modules.colis.service import ColisService
from app.modules.colis.statuts import StatutColis
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService
from tests.unit.helpers import (
    DATE,
    compte_client,
    compte_gestionnaire,
    compte_livreur,
    un_colis,
)

CREATION = ColisCreate(
    description="Documents", poids=2, ville_destination="Rabat", id_destinataire=1, id_zone=1
)


@pytest.fixture
def service(db):
    service = ColisService(db)
    service.repository = create_autospec(ColisRepository, instance=True)
    service.zones = create_autospec(ZoneService, instance=True)
    service.clients = create_autospec(ClientService, instance=True)
    service.destinataires = create_autospec(DestinataireService, instance=True)
    service.livreurs = create_autospec(LivreurService, instance=True)
    return service


def trouve(service, colis):
    service.repository.get_by_id.return_value = colis
    return colis


# --- création et historique ---


def test_creation_ajoute_l_historique_et_valide(service, db):
    def attribuer_id(colis):
        colis.id = 7
        return colis

    service.repository.add.side_effect = attribuer_id
    colis = service.create(CREATION, compte_client(1))

    assert colis.id_client_expediteur == 1
    service.clients.get.assert_called_once_with(1)
    service.zones.get.assert_called_once_with(1)
    service.repository.add_historique.assert_called_once_with(7, StatutColis.CREE, "Colis créé")
    db.commit.assert_called_once()


def test_client_ne_cree_pas_pour_un_autre(service, db):
    data = CREATION.model_copy(update={"id_client_expediteur": 2})
    with pytest.raises(ForbiddenError):
        service.create(data, compte_client(1))
    service.repository.add.assert_not_called()
    db.commit.assert_not_called()


def test_gestionnaire_doit_preciser_le_client(service):
    with pytest.raises(BusinessRuleError):
        service.create(CREATION, compte_gestionnaire())


def test_gestionnaire_cree_pour_un_client(service):
    service.repository.add.side_effect = lambda colis: colis
    data = CREATION.model_copy(update={"id_client_expediteur": 5})
    service.create(data, compte_gestionnaire())
    service.clients.get.assert_called_once_with(5)


def test_colis_introuvable(service):
    service.repository.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        service.get(1)


# --- transitions de statut ---


@pytest.mark.parametrize(
    ("actuel", "nouveau"),
    [(StatutColis.CREE, StatutColis.COLLECTE), (StatutColis.COLLECTE, StatutColis.EN_STOCK)],
)
def test_transition_valide(service, db, actuel, nouveau):
    trouve(service, un_colis(statut=actuel))
    resultat = service.change_status(1, ChangementStatut(statut=nouveau), compte_gestionnaire())
    assert resultat.statut == nouveau
    service.repository.add_historique.assert_called_once_with(1, nouveau, None)
    db.commit.assert_called_once()


@pytest.mark.parametrize(
    ("actuel", "nouveau"),
    [
        (StatutColis.CREE, StatutColis.LIVRE),
        (StatutColis.CREE, StatutColis.EN_STOCK),
        (StatutColis.EN_STOCK, StatutColis.CREE),
        (StatutColis.LIVRE, StatutColis.LIVRE),
    ],
)
def test_transition_interdite(service, db, actuel, nouveau):
    colis = trouve(service, un_colis(statut=actuel))
    with pytest.raises(ConflictError):
        service.change_status(1, ChangementStatut(statut=nouveau), compte_gestionnaire())
    assert colis.statut == actuel
    service.repository.add_historique.assert_not_called()
    db.commit.assert_not_called()


def test_transit_exige_un_livreur(service):
    trouve(service, un_colis(statut=StatutColis.EN_STOCK, id_livreur=None))
    with pytest.raises(BusinessRuleError):
        service.change_status(
            1, ChangementStatut(statut=StatutColis.EN_TRANSIT), compte_gestionnaire()
        )


def test_le_livreur_assigne_met_en_transit(service):
    trouve(service, un_colis(statut=StatutColis.EN_STOCK, id_livreur=3))
    resultat = service.change_status(
        1, ChangementStatut(statut=StatutColis.EN_TRANSIT), compte_livreur(3)
    )
    assert resultat.statut == StatutColis.EN_TRANSIT


def test_livraison_sans_preuve_refusee(service, db):
    colis = trouve(service, un_colis(statut=StatutColis.EN_TRANSIT, id_livreur=3))
    with pytest.raises(BusinessRuleError):
        service.change_status(1, ChangementStatut(statut=StatutColis.LIVRE), compte_livreur(3))
    assert colis.statut == StatutColis.EN_TRANSIT
    assert colis.preuve_livraison is None
    db.commit.assert_not_called()


def test_livraison_avec_preuve(service, db):
    colis = trouve(service, un_colis(statut=StatutColis.EN_TRANSIT, id_livreur=3))
    data = ChangementStatut(statut=StatutColis.LIVRE, preuve_livraison="Signé par M. Benani")
    service.change_status(1, data, compte_livreur(3))
    assert colis.statut == StatutColis.LIVRE
    assert colis.preuve_livraison == "Signé par M. Benani"
    db.commit.assert_called_once()


# --- affectation et modification ---


def test_affectation_dans_la_meme_zone(service, db):
    colis = trouve(service, un_colis(id_zone=2))
    service.livreurs.get.return_value = Livreur(id=5, id_zone=2)
    resultat = service.assign(1, Affectation(id_livreur=5))
    assert resultat.id_livreur == 5
    assert colis.id_livreur == 5
    db.commit.assert_called_once()


def test_affectation_dans_une_autre_zone_refusee(service, db):
    colis = trouve(service, un_colis(id_zone=2))
    service.livreurs.get.return_value = Livreur(id=5, id_zone=3)
    with pytest.raises(BusinessRuleError):
        service.assign(1, Affectation(id_livreur=5))
    assert colis.id_livreur is None
    db.commit.assert_not_called()


def test_colis_livre_non_affectable_ni_modifiable(service):
    trouve(service, un_colis(statut=StatutColis.LIVRE))
    with pytest.raises(ConflictError):
        service.assign(1, Affectation(id_livreur=5))
    with pytest.raises(ConflictError):
        service.update(1, ColisUpdate(description="Autre"))


def test_changement_de_zone_retire_le_livreur(service):
    colis = trouve(service, un_colis(id_zone=1, id_livreur=3))
    service.update(1, ColisUpdate(id_zone=2))
    service.zones.get.assert_called_once_with(2)
    assert colis.id_zone == 2
    assert colis.id_livreur is None


# --- propriété des ressources ---


@pytest.mark.parametrize(
    ("utilisateur", "autorise"),
    [
        (compte_gestionnaire(), True),
        (compte_livreur(3), True),
        (compte_livreur(4), False),
        (compte_client(1), True),
        (compte_client(2), False),
    ],
)
def test_acces_au_colis(service, utilisateur, autorise):
    trouve(service, un_colis(id_livreur=3, id_client_expediteur=1))
    if autorise:
        assert service.get_accessible(1, utilisateur).id == 1
    else:
        with pytest.raises(ForbiddenError):
            service.get_accessible(1, utilisateur)


def test_historique_d_un_colis_etranger_refuse(service):
    trouve(service, un_colis(id_client_expediteur=1))
    with pytest.raises(ForbiddenError):
        service.get_historique(1, compte_client(2))
    service.repository.get_historique.assert_not_called()


def filtres_appliques(service, utilisateur) -> ColisFilters:
    service.repository.search.return_value = []
    service.repository.count.return_value = 0
    demande = ColisFilters(id_livreur=99, id_client_expediteur=98)
    service.get_page(PageParams(page=1, size=20), demande, utilisateur)
    return service.repository.search.call_args.args[0]


def test_le_livreur_ne_voit_que_ses_colis(service):
    assert filtres_appliques(service, compte_livreur(3)).id_livreur == 3


def test_le_client_ne_voit_que_ses_colis(service):
    assert filtres_appliques(service, compte_client(1)).id_client_expediteur == 1


def test_le_gestionnaire_garde_ses_filtres(service):
    filtres = filtres_appliques(service, compte_gestionnaire())
    assert (filtres.id_livreur, filtres.id_client_expediteur) == (99, 98)


# --- statut public ---


def entree(identifiant: int, jour: int) -> HistoriqueLivraison:
    return HistoriqueLivraison(
        id=identifiant,
        id_colis=1,
        statut=StatutColis.CREE,
        date_changement=datetime(2026, 12, jour, 9, 0, tzinfo=UTC),
    )


def test_statut_public_par_id(service):
    trouve(service, un_colis())
    service.repository.get_historique.return_value = [entree(1, 20), entree(2, 21)]
    _, derniere = service.get_statut_public("1")
    assert derniere == datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
    service.repository.get_by_id.assert_called_once_with(1)


def test_statut_public_par_numero_de_suivi(service):
    service.repository.get_by_numero_suivi.return_value = un_colis()
    service.repository.get_historique.return_value = []
    _, derniere = service.get_statut_public(" sl-abcde12345 ")
    service.repository.get_by_numero_suivi.assert_called_once_with("SL-ABCDE12345")
    service.repository.get_by_id.assert_not_called()
    assert derniere == DATE


def test_statut_public_nombre_trop_long(service):
    service.repository.get_by_numero_suivi.return_value = None
    with pytest.raises(NotFoundError):
        service.get_statut_public("99999999999999")
    service.repository.get_by_id.assert_not_called()


def test_suppression_valide_la_transaction(service, db):
    colis = trouve(service, un_colis())
    service.delete(1)
    service.repository.delete.assert_called_once_with(colis)
    db.commit.assert_called_once()
