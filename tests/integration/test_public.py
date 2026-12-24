# test_public.py
def test_statut_public_par_id_et_par_numero(anonyme, creer_colis):
    colis = creer_colis()
    for identifiant in (colis["id"], colis["numero_suivi"], colis["numero_suivi"].lower()):
        reponse = anonyme.get(f"/public/colis/{identifiant}/statut")
        assert reponse.status_code == 200
        assert set(reponse.json()) == {"statut", "derniere_mise_a_jour", "ville_destination"}
        assert reponse.json()["statut"] == "cree"


def test_statut_public_introuvable(anonyme):
    assert anonyme.get("/public/colis/999/statut").status_code == 404
    assert anonyme.get("/public/colis/99999999999999/statut").status_code == 404
    assert anonyme.get("/public/colis/SL-INCONNU000/statut").status_code == 404


def test_ancienne_route_suivi_supprimee(anonyme, creer_colis):
    colis = creer_colis()
    assert anonyme.get(f"/suivi/{colis['numero_suivi']}").status_code == 404
