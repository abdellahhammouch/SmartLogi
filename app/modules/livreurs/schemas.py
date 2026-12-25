from pydantic import BaseModel, ConfigDict, Field

from app.core.validation import IdField

PHONE = r"^0[5-7][0-9]{8}$"


class LivreurCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "nom": "Alami",
                    "prenom": "Ahmed",
                    "telephone": "0612345678",
                    "vehicule": "Moto",
                    "id_zone": 1,
                }
            ]
        },
    )

    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    telephone: str = Field(pattern=PHONE)
    vehicule: str = Field(min_length=2, max_length=50)
    id_zone: IdField


class LivreurUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    telephone: str | None = Field(default=None, pattern=PHONE)
    vehicule: str | None = Field(default=None, min_length=2, max_length=50)
    id_zone: IdField | None = None


class LivreurResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    id_zone: int
