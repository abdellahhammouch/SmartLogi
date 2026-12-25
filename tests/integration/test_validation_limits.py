import pytest

EXTREME_IDS = ("0", "-1", "2147483648", "99999999999999999999", "invalide")


@pytest.mark.parametrize("value", EXTREME_IDS)
def test_identifiants_de_chemin_hors_bornes_retournent_422(gestionnaire, value):
    requetes = (
        ("get", f"/zones/{value}", {}),
        ("get", f"/livreurs/{value}", {}),
        (
            "post",
            f"/livreurs/{value}/compte",
            {"json": {"email": "test@example.ma", "password": "MotDePasse123!"}},
        ),
        ("get", f"/clients/{value}", {}),
        ("get", f"/destinataires/{value}", {}),
        ("get", f"/colis/{value}", {}),
        ("get", f"/colis/{value}/historique", {}),
        ("patch", f"/colis/{value}/statut", {"json": {"statut": "collecte"}}),
    )
    for methode, url, options in requetes:
        response = getattr(gestionnaire, methode)(url, **options)
        assert response.status_code == 422, (url, response.text)


@pytest.mark.parametrize("value", EXTREME_IDS)
def test_identifiants_de_requete_hors_bornes_retournent_422(gestionnaire, value):
    urls = (
        f"/livreurs?id_zone={value}",
        f"/colis?id_zone={value}",
        f"/colis?id_livreur={value}",
        f"/colis?id_client_expediteur={value}",
    )
    for url in urls:
        response = gestionnaire.get(url)
        assert response.status_code == 422, (url, response.text)


@pytest.mark.parametrize("value", EXTREME_IDS)
def test_identifiants_de_corps_hors_bornes_retournent_422(gestionnaire, value):
    cas = (
        (
            "post",
            "/livreurs",
            {
                "nom": "Alami",
                "prenom": "Ahmed",
                "telephone": "0612345678",
                "vehicule": "Moto",
                "id_zone": value,
            },
        ),
        ("patch", "/livreurs/1", {"id_zone": value}),
        (
            "post",
            "/colis",
            {
                "description": "Documents",
                "poids": 1,
                "ville_destination": "Rabat",
                "id_client_expediteur": value,
                "id_destinataire": 1,
                "id_zone": 1,
            },
        ),
        (
            "post",
            "/colis",
            {
                "description": "Documents",
                "poids": 1,
                "ville_destination": "Rabat",
                "id_client_expediteur": 1,
                "id_destinataire": value,
                "id_zone": 1,
            },
        ),
        (
            "post",
            "/colis",
            {
                "description": "Documents",
                "poids": 1,
                "ville_destination": "Rabat",
                "id_client_expediteur": 1,
                "id_destinataire": 1,
                "id_zone": value,
            },
        ),
        ("patch", "/colis/1", {"id_destinataire": value}),
        ("patch", "/colis/1", {"id_zone": value}),
        ("post", "/colis/1/affectation", {"id_livreur": value}),
    )
    for methode, url, body in cas:
        response = getattr(gestionnaire, methode)(url, json=body)
        assert response.status_code == 422, (url, body, response.text)


def test_parametres_de_pagination_extremes_retournent_422(gestionnaire):
    for url in (
        "/zones?page=99999999999999999999",
        "/zones?size=0",
    ):
        response = gestionnaire.get(url)
        assert response.status_code == 422, (url, response.text)
