# test_zones.py
def zone(**changes):
    return {"nom": "Casablanca Centre", "code_postal": "20000"} | changes


def test_creer_zone(gestionnaire):
    reponse = gestionnaire.post("/zones", json=zone())
    assert reponse.status_code == 201
    assert reponse.json()["code_postal"] == "20000"


def test_code_postal_en_double(gestionnaire):
    gestionnaire.post("/zones", json=zone())
    assert gestionnaire.post("/zones", json=zone(nom="Autre")).status_code == 409


def test_code_postal_invalide(gestionnaire):
    assert gestionnaire.post("/zones", json=zone(code_postal="abc")).status_code == 422


def test_zone_inconnue(gestionnaire):
    assert gestionnaire.get("/zones/999").status_code == 404


def test_modifier_zone_partiellement(gestionnaire):
    zone_id = gestionnaire.post("/zones", json=zone()).json()["id"]
    reponse = gestionnaire.patch(f"/zones/{zone_id}", json={"nom": "Nouveau nom"})
    assert reponse.status_code == 200
    assert reponse.json()["nom"] == "Nouveau nom"
    assert reponse.json()["code_postal"] == "20000"


def test_supprimer_zone(gestionnaire):
    zone_id = gestionnaire.post("/zones", json=zone()).json()["id"]
    assert gestionnaire.delete(f"/zones/{zone_id}").status_code == 204
    assert gestionnaire.get(f"/zones/{zone_id}").status_code == 404


def test_liste_paginee(gestionnaire):
    for i in range(3):
        gestionnaire.post("/zones", json=zone(nom=f"Zone {i}", code_postal=f"2000{i}"))
    corps = gestionnaire.get("/zones", params={"size": 2}).json()
    assert corps["total"] == 3
    assert len(corps["items"]) == 2
