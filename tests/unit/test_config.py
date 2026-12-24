import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_variable_llm_model_vide_utilise_la_valeur_par_defaut(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://audit:audit@localhost/audit")
    monkeypatch.setenv("JWT_SECRET_KEY", "secret-factice-pour-test")
    monkeypatch.setenv("LLM_MODEL", "")

    settings = Settings(_env_file=None)

    assert settings.llm_model == "customer-support"


def test_variables_obligatoires_vides_restent_invalides(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("JWT_SECRET_KEY", "")

    with pytest.raises(ValidationError) as erreur:
        Settings(_env_file=None)

    champs_invalides = {item["loc"][0] for item in erreur.value.errors()}
    assert {"database_url", "jwt_secret_key"} <= champs_invalides
