# test_livreurs.py
def corps(zone, **changes):
    return {
        "nom": "Idrissi",
        "prenom": "Youssef",
        "telephone": "0698765432",
        "vehicule": "Camionnette",
        "id_zone": zone["id"],
    } | changes


def test_zone_inconnue(gestionnaire, zone):
    assert gestionnaire.post("/livreurs", json=corps(zone, id_zone=999)).status_code == 404


def test_telephone_en_double(gestionnaire, zone, livreur):
    reponse = gestionnaire.post("/livreurs", json=corps(zone, telephone="0612345678"))
    assert reponse.status_code == 409


def test_recherche_par_mot_cle(gestionnaire, livreur):
    assert gestionnaire.get("/livreurs", params={"q": "ahm"}).json()["total"] == 1
    assert gestionnaire.get("/livreurs", params={"q": "zzz"}).json()["total"] == 0


def test_zone_avec_livreurs_non_supprimable(gestionnaire, zone, livreur):
    assert gestionnaire.delete(f"/zones/{zone['id']}").status_code == 409


def test_creation_du_compte_livreur(gestionnaire, livreur):
    url = f"/livreurs/{livreur['id']}/compte"
    donnees = {"email": "ahmed@test.ma", "password": "MotDePasse123!"}
    reponse = gestionnaire.post(url, json=donnees)
    assert reponse.status_code == 201
    assert reponse.json()["role"] == "LIVREUR"
    assert reponse.json()["id_livreur"] == livreur["id"]
    assert gestionnaire.post(url, json=donnees).status_code == 409
    assert gestionnaire.post("/livreurs/999/compte", json=donnees).status_code == 404
