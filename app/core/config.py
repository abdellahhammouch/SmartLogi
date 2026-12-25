from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    database_url: str
    first_gestionnaire_email: str = ""
    first_gestionnaire_password: str = ""

    llm_api_url: str = "http://localhost:8001/v1"
    llm_model: str = "customer-support"
    llm_api_key: str = ""
    llm_timeout_seconds: float = 60.0

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30


settings = Settings()  # type: ignore[call-arg]  # Values are loaded from environment settings.
