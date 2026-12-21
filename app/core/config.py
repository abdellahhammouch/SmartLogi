from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    api_key: str

    llm_api_url: str = "http://localhost:8001/v1"
    llm_model: str = "customer-support"
    llm_api_key: str = ""
    llm_timeout_seconds: float = 60.0


settings = Settings()