from datetime import datetime

from app.modules.auth import mapper as auth_mapper
from app.modules.auth.roles import RoleUtilisateur
from app.modules.colis import mapper as colis_mapper
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.colis.statuts import PrioriteColis, StatutColis
from app.modules.zones import mapper as zone_mapper
from app.modules.zones.models import Zone
from app.shared.mapper import apply_update
from app.shared.schemas import PersonneUpdate
from tests.unit.helpers import DATE, compte_client, un_colis, un_utilisateur


def test_colis_vers_reponse():
    reponse = colis_mapper.to_response(un_colis(id=3, id_livreur=8))
    assert reponse.id == 3
    assert reponse.id_livreur == 8
    assert reponse.numero_suivi == "SL-ABCDE12345"
    assert reponse.statut == StatutColis.CREE


def test_creation_vers_modele():
    data = ColisCreate(
        description="Documents",
        poids=2,
        priorite="haute",
        ville_destination="Rabat",
        id_destinataire=4,
        id_zone=2,
    )
    colis = colis_mapper.to_model(data, id_client_expediteur=9)
    assert (colis.id_client_expediteur, colis.id_destinataire, colis.id_zone) == (9, 4, 2)
    assert colis.priorite == PrioriteColis.HAUTE


def test_modification_partielle():
    colis = un_colis(description="Avant", poids=1.5)
    colis_mapper.apply_update(colis, ColisUpdate(description="Après"))
    assert colis.description == "Après"
    assert colis.poids == 1.5


def test_modification_ignore_les_valeurs_nulles():
    colis = un_colis(description="Avant")
    colis_mapper.apply_update(colis, ColisUpdate(description=None))
    assert colis.description == "Avant"


def test_statut_public_ne_contient_que_trois_champs():
    reponse = colis_mapper.to_statut_public(un_colis(), DATE)
    assert set(reponse.model_dump()) == {"statut", "derniere_mise_a_jour", "ville_destination"}


def test_zone_vers_reponse():
    reponse = zone_mapper.to_response(Zone(id=2, nom="Rabat", code_postal="10000"))
    assert (reponse.id, reponse.nom, reponse.code_postal) == (2, "Rabat", "10000")


def test_modification_partielle_d_une_personne():
    personne = compte_client()  # un objet quelconque avec des attributs modifiables
    personne.email = "avant@test.ma"
    apply_update(personne, PersonneUpdate(email="apres@test.ma"))
    assert personne.email == "apres@test.ma"


def test_reponse_utilisateur_sans_mot_de_passe():
    reponse = auth_mapper.to_response(un_utilisateur(RoleUtilisateur.GESTIONNAIRE))
    assert "mot_de_passe_hash" not in reponse.model_dump()
    assert isinstance(reponse.date_creation, datetime)
