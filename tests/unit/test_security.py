import base64
import json
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import settings
from app.core.exceptions import AuthenticationError
from app.core.passwords import hash_password, verify_password
from app.core.tokens import create_access_token, decode_access_token


def test_le_mot_de_passe_n_est_pas_stocke_en_clair():
    empreinte = hash_password("MotDePasse123!")
    assert empreinte != "MotDePasse123!"
    assert empreinte.startswith("$argon2")


def test_verification_du_mot_de_passe():
    empreinte = hash_password("MotDePasse123!")
    assert verify_password("MotDePasse123!", empreinte)
    assert not verify_password("autre-mot-de-passe", empreinte)


def test_deux_hashs_du_meme_mot_de_passe_different():
    assert hash_password("MotDePasse123!") != hash_password("MotDePasse123!")


def test_token_valide():
    payload = decode_access_token(create_access_token(5, "LIVREUR"))
    assert payload["sub"] == "5"
    assert payload["role"] == "LIVREUR"
    assert "exp" in payload


def test_token_expire(monkeypatch):
    monkeypatch.setattr(settings, "access_token_expire_minutes", -1)
    with pytest.raises(AuthenticationError):
        decode_access_token(create_access_token(5, "LIVREUR"))


def test_token_signe_avec_une_autre_cle():
    faux = jwt.encode(
        {"sub": "1", "role": "GESTIONNAIRE", "exp": datetime.now(UTC) + timedelta(minutes=5)},
        "k" * 40,
        algorithm=settings.jwt_algorithm,
    )
    with pytest.raises(AuthenticationError):
        decode_access_token(faux)


def test_token_modifie_apres_signature():
    entete, _, signature = create_access_token(5, "LIVREUR").split(".")
    pirate = json.dumps({"sub": "1", "role": "GESTIONNAIRE", "exp": 9999999999})
    charge = base64.urlsafe_b64encode(pirate.encode()).rstrip(b"=").decode()
    with pytest.raises(AuthenticationError):
        decode_access_token(f"{entete}.{charge}.{signature}")


def test_token_sans_signature_refuse():
    sans_signature = jwt.encode(
        {"sub": "1", "role": "GESTIONNAIRE", "exp": datetime.now(UTC) + timedelta(minutes=5)},
        None,
        algorithm="none",
    )
    with pytest.raises(AuthenticationError):
        decode_access_token(sans_signature)


def test_token_sans_expiration_refuse():
    sans_exp = jwt.encode(
        {"sub": "1", "role": "LIVREUR"}, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )
    with pytest.raises(AuthenticationError):
        decode_access_token(sans_exp)


def test_texte_quelconque_refuse():
    with pytest.raises(AuthenticationError):
        decode_access_token("pas-un-token")
