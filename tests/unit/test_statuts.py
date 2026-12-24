from itertools import product

import pytest

from app.modules.colis.statuts import TRANSITIONS, StatutColis, transition_valide

VALIDES = list(TRANSITIONS.items())
INVALIDES = [(a, b) for a, b in product(StatutColis, StatutColis) if TRANSITIONS.get(a) != b]


@pytest.mark.parametrize(("actuel", "nouveau"), VALIDES)
def test_transition_valide(actuel, nouveau):
    assert transition_valide(actuel, nouveau)


@pytest.mark.parametrize(("actuel", "nouveau"), INVALIDES)
def test_transition_invalide(actuel, nouveau):
    assert not transition_valide(actuel, nouveau)


def test_livre_est_un_etat_final():
    assert StatutColis.LIVRE not in TRANSITIONS
