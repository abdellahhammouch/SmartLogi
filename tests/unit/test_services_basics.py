from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import PageParams
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientCreate, ClientUpdate
from app.modules.clients.service import ClientService
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurCreate, LivreurUpdate
from app.modules.livreurs.service import LivreurService
from app.shared.schemas import PersonneUpdate
from app.shared.service import PersonneService


def _client() -> ClientExpediteur:
    return ClientExpediteur(
        id=4,
        nom="Tazi",
        prenom="Sara",
        email="sara@example.ma",
        telephone="0612345678",
        adresse="12 rue Hassan II",
    )


def _livreur() -> Livreur:
    return Livreur(
        id=8,
        nom="Alami",
        prenom="Ahmed",
        telephone="0612345679",
        vehicule="Moto",
        id_zone=3,
    )


def test_client_creation_et_email_duplique():
    db = MagicMock()
    service = ClientService(db)
    service.repository.get_by_email = MagicMock(return_value=None)
    created = service.create(
        ClientCreate(
            nom="Tazi",
            prenom="Sara",
            email="sara@example.ma",
            telephone="0612345678",
            adresse="12 rue Hassan II",
        )
    )
    assert created.email == "sara@example.ma"
    db.commit.assert_called_once()

    service.repository.get_by_email = MagicMock(return_value=_client())
    with pytest.raises(ConflictError):
        service.create(
            ClientCreate(
                nom="Tazi",
                prenom="Sara",
                email="sara@example.ma",
                telephone="0612345678",
                adresse="12 rue Hassan II",
            )
        )


def test_client_modification_verifie_un_nouvel_email():
    db = MagicMock()
    service = ClientService(db)
    client = _client()
    service.repository.get_by_id = MagicMock(return_value=client)
    service.repository.get_by_email = MagicMock(return_value=None)

    result = service.update(4, ClientUpdate(email="autre@example.ma"))

    assert result.email == "autre@example.ma"
    db.commit.assert_called_once()


def test_service_personne_page_et_introuvable():
    db = MagicMock()
    repository = MagicMock()
    client = _client()
    repository.get_all.return_value = [client]
    repository.count.return_value = 1
    repository.get_by_id.return_value = None
    service = PersonneService[ClientExpediteur](db, repository)
    service.label = "Client"

    items, total = service.get_page(PageParams(page=2, size=5), "Sara")

    assert items == [client]
    assert total == 1
    repository.get_all.assert_called_once_with(5, 5, "Sara")
    with pytest.raises(NotFoundError):
        service.get(99)


def test_service_personne_ajoute_modifie_et_supprime():
    db = MagicMock()
    repository = MagicMock()
    client = _client()
    repository.get_by_id.return_value = client
    service = PersonneService[ClientExpediteur](db, repository)
    service.label = "Client"

    service.add(client)
    service.update(4, PersonneUpdate(nom="Nouveau nom"))
    service.delete(4)

    assert client.nom == "Nouveau nom"
    assert db.commit.call_count == 3


def test_livreur_page_et_introuvable():
    db = MagicMock()
    service = LivreurService(db)
    service.repository.get_all = MagicMock(return_value=[_livreur()])
    service.repository.count = MagicMock(return_value=1)
    service.repository.get_by_id = MagicMock(return_value=None)

    items, total = service.get_page(PageParams(page=1, size=10), None, 3)

    assert len(items) == 1
    assert total == 1
    with pytest.raises(NotFoundError):
        service.get(99)


def test_livreur_creation_et_telephone_duplique():
    db = MagicMock()
    service = LivreurService(db)
    service.zones.get = MagicMock(return_value=SimpleNamespace(id=3))
    service.repository.get_by_telephone = MagicMock(return_value=None)
    service.repository.add = MagicMock(return_value=_livreur())
    data = LivreurCreate(
        nom="Alami", prenom="Ahmed", telephone="0612345679", vehicule="Moto", id_zone=3
    )

    assert service.create(data).id == 8
    db.commit.assert_called_once()

    service.repository.get_by_telephone = MagicMock(return_value=_livreur())
    with pytest.raises(ConflictError):
        service.create(data)


def test_livreur_modification_et_suppression():
    db = MagicMock()
    service = LivreurService(db)
    livreur = _livreur()
    service.repository.get_by_id = MagicMock(return_value=livreur)
    service.zones.get = MagicMock(return_value=SimpleNamespace(id=9))
    service.repository.get_by_telephone = MagicMock(return_value=None)

    result = service.update(8, LivreurUpdate(telephone="0612345600", id_zone=9))
    assert result.telephone == "0612345600"
    assert result.id_zone == 9
    service.delete(8)
    assert db.commit.call_count == 2
