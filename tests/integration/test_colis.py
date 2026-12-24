def statut(client, colis_id, valeur, **extra):
    return client.patch(f"/colis/{colis_id}/statut", json={"statut": valeur, **extra})


def affecter(client, colis_id, livreur_id):
    return client.post(f"/colis/{colis_id}/affectation", json={"id_livreur": livreur_id})


def test_creation_genere_historique(expediteur, creer_colis):
    colis = creer_colis()
    assert colis["statut"] == "cree"
    assert colis["numero_suivi"].startswith("SL-")
    historique = expediteur.get(f"/colis/{colis['id']}/historique").json()
    assert [h["statut"] for h in historique] == ["cree"]


def test_gestionnaire_doit_preciser_le_client(gestionnaire, destinataire, zone, id_expediteur):
    payload = {
        "description": "Documents",
        "poids": 1,
        "ville_destination": "Rabat",
        "id_destinataire": destinataire["id"],
        "id_zone": zone["id"],
    }
    assert gestionnaire.post("/colis", json=payload).status_code == 422
    avec_client = payload | {"id_client_expediteur": id_expediteur}
    assert gestionnaire.post("/colis", json=avec_client).status_code == 201


def test_destinataire_inconnu(expediteur, zone):
    reponse = expediteur.post(
        "/colis",
        json={
            "description": "Documents",
            "poids": 1,
            "ville_destination": "Rabat",
            "id_destinataire": 999,
            "id_zone": zone["id"],
        },
    )
    assert reponse.status_code == 404


def test_transition_interdite(gestionnaire, creer_colis):
    assert statut(gestionnaire, creer_colis()["id"], "livre").status_code == 409


def test_affectation_livreur_autre_zone(gestionnaire, creer_colis):
    zone2 = gestionnaire.post("/zones", json={"nom": "Rabat", "code_postal": "10000"}).json()
    livreur2 = gestionnaire.post(
        "/livreurs",
        json={
            "nom": "Fassi",
            "prenom": "Karim",
            "telephone": "0687654321",
            "vehicule": "Moto",
            "id_zone": zone2["id"],
        },
    ).json()
    assert affecter(gestionnaire, creer_colis()["id"], livreur2["id"]).status_code == 422


def test_transit_sans_livreur(gestionnaire, creer_colis):
    colis_id = creer_colis()["id"]
    assert statut(gestionnaire, colis_id, "collecte").status_code == 200
    assert statut(gestionnaire, colis_id, "en_stock").status_code == 200
    assert statut(gestionnaire, colis_id, "en_transit").status_code == 422


def test_cycle_de_vie_complet(gestionnaire, livreur_connecte, livreur, expediteur, creer_colis):
    colis_id = creer_colis()["id"]
    assert affecter(gestionnaire, colis_id, livreur["id"]).status_code == 200
    for valeur in ("collecte", "en_stock", "en_transit"):
        assert statut(livreur_connecte, colis_id, valeur).status_code == 200
    assert statut(livreur_connecte, colis_id, "livre").status_code == 422
    reponse = statut(livreur_connecte, colis_id, "livre", preuve_livraison="Signé par M. Benani")
    assert reponse.status_code == 200
    historique = expediteur.get(f"/colis/{colis_id}/historique").json()
    assert [h["statut"] for h in historique] == [
        "cree",
        "collecte",
        "en_stock",
        "en_transit",
        "livre",
    ]
    assert (
        gestionnaire.patch(f"/colis/{colis_id}", json={"description": "Autre"}).status_code == 409
    )


def test_filtres_et_tri_par_priorite(gestionnaire, creer_colis):
    creer_colis(priorite="basse")
    creer_colis(priorite="haute")
    creer_colis(priorite="normale")
    assert gestionnaire.get("/colis", params={"priorite": "haute"}).json()["total"] == 1
    assert gestionnaire.get("/colis", params={"statut": "livre"}).json()["total"] == 0
    tri = {"sort_by": "priorite", "order": "desc"}
    items = gestionnaire.get("/colis", params=tri).json()["items"]
    assert [c["priorite"] for c in items] == ["haute", "normale", "basse"]


def test_tri_invalide(gestionnaire):
    assert gestionnaire.get("/colis", params={"sort_by": "prix"}).status_code == 422
