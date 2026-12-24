from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.modules.auth.roles import RoleUtilisateur
from app.shared.schemas import PersonneCreate


class RegisterRequest(PersonneCreate):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "nom": "Tazi",
                    "prenom": "Sara",
                    "email": "sara@example.ma",
                    "telephone": "0612345678",
                    "adresse": "12 rue Hassan II, Casablanca",
                    "password": "MotDePasse123!",  # nosec B105
                }
            ]
        }
    )
    password: str = Field(min_length=8, max_length=128)


class UtilisateurResponse(BaseModel):
    id: int
    email: str
    role: RoleUtilisateur
    actif: bool
    date_creation: datetime
    id_livreur: int | None
    id_client_expediteur: int | None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105


class CompteLivreurCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()
