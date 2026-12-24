import pytest

ROUTES = [
    ("get", "/zones"),
    ("get", "/livreurs"),
    ("get", "/clients"),
    ("get", "/destinataires"),
    ("get", "/colis"),
    ("get", "/colis/1"),
    ("post", "/colis"),
    ("get", "/auth/me"),
]


@pytest.mark.parametrize(("methode", "url"), ROUTES)
def test_401_sans_token(anonyme, methode, url):
    kwargs = {"json": {}} if methode == "post" else {}
    assert getattr(anonyme, methode)(url, **kwargs).status_code == 401


def test_openapi_expose_uniquement_les_routes_publiques_autorisees(anonyme):
    publiques = {
        ("POST", "/auth/register"),
        ("POST", "/auth/login"),
        ("GET", "/public/colis/{identifiant}/statut"),
        ("POST", "/chatbot/messages"),
    }
    response = anonyme.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    operations_publiques = set()

    for chemin, operations in schema["paths"].items():
        for methode, operation in operations.items():
            if methode.upper() not in {"GET", "POST", "PATCH", "PUT", "DELETE"}:
                continue
            cle = (methode.upper(), chemin)
            securite = operation.get("security", [])
            assert operation.get("summary"), cle
            assert operation.get("description"), cle
            if not securite:
                operations_publiques.add(cle)
            else:
                assert any("OAuth2PasswordBearer" in schema for schema in securite), cle
                assert "401" in operation["responses"], cle

    assert operations_publiques == publiques


def test_client_lit_les_zones_mais_ne_les_modifie_pas(expediteur):
    assert expediteur.get("/zones").status_code == 200
    reponse = expediteur.post("/zones", json={"nom": "X", "code_postal": "20000"})
    assert reponse.status_code == 403


def test_gestion_reservee_au_gestionnaire(expediteur, livreur_connecte):
    for utilisateur in (expediteur, livreur_connecte):
        for url in ("/livreurs", "/clients", "/destinataires"):
            assert utilisateur.get(url).status_code == 403


def test_actions_de_gestion_interdites(expediteur, livreur_connecte, livreur, creer_colis):
    colis_id = creer_colis()["id"]
    for utilisateur in (expediteur, livreur_connecte):
        affecter = utilisateur.post(
            f"/colis/{colis_id}/affectation", json={"id_livreur": livreur["id"]}
        )
        assert affecter.status_code == 403
        assert utilisateur.delete(f"/colis/{colis_id}").status_code == 403
        assert utilisateur.patch(f"/colis/{colis_id}", json={"description": "x"}).status_code == 403
    assert (
        expediteur.patch(f"/colis/{colis_id}/statut", json={"statut": "collecte"}).status_code
        == 403
    )
    assert livreur_connecte.post("/colis", json={}).status_code == 403


def test_client_ne_voit_que_ses_colis(gestionnaire, expediteur, nouvel_expediteur, creer_colis):
    creer_colis()
    autre = nouvel_expediteur("autre@test.ma", "0661000009")
    assert autre.get("/colis").json()["total"] == 0
    assert expediteur.get("/colis").json()["total"] == 1
    assert gestionnaire.get("/colis").json()["total"] == 1


def test_client_ne_lit_pas_le_colis_d_un_autre(nouvel_expediteur, creer_colis):
    colis_id = creer_colis()["id"]
    autre = nouvel_expediteur("autre@test.ma", "0661000009")
    assert autre.get(f"/colis/{colis_id}").status_code == 403
    assert autre.get(f"/colis/{colis_id}/historique").status_code == 403


def test_client_n_utilise_pas_le_destinataire_d_un_autre(nouvel_expediteur, destinataire, zone):
    autre = nouvel_expediteur("autre@test.ma", "0661000009")
    assert autre.get(f"/destinataires/{destinataire['id']}").status_code == 403
    reponse = autre.post(
        "/colis",
        json={
            "description": "Documents",
            "poids": 1,
            "ville_destination": "Rabat",
            "id_destinataire": destinataire["id"],
            "id_zone": zone["id"],
        },
    )
    assert reponse.status_code == 403


def test_client_ne_cree_pas_pour_un_autre(nouvel_expediteur, expediteur, destinataire, zone):
    autre = nouvel_expediteur("autre@test.ma", "0661000009")
    autre_id = autre.get("/auth/me").json()["id_client_expediteur"]
    reponse = expediteur.post(
        "/colis",
        json={
            "description": "Documents",
            "poids": 1,
            "ville_destination": "Rabat",
            "id_destinataire": destinataire["id"],
            "id_zone": zone["id"],
            "id_client_expediteur": autre_id,
        },
    )
    assert reponse.status_code == 403


def test_livreur_ne_voit_que_ses_colis(gestionnaire, livreur_connecte, livreur, creer_colis):
    colis_id = creer_colis()["id"]
    assert livreur_connecte.get("/colis").json()["total"] == 0
    assert livreur_connecte.get(f"/colis/{colis_id}").status_code == 403
    assert (
        livreur_connecte.patch(f"/colis/{colis_id}/statut", json={"statut": "collecte"}).status_code
        == 403
    )
    gestionnaire.post(f"/colis/{colis_id}/affectation", json={"id_livreur": livreur["id"]})
    assert livreur_connecte.get("/colis").json()["total"] == 1
    assert livreur_connecte.get(f"/colis/{colis_id}").status_code == 200
