from pydantic import BaseModel, ConfigDict, Field

PHONE = r"^0[5-7][0-9]{8}$"


class LivreurCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    telephone: str = Field(pattern=PHONE)
    vehicule: str = Field(min_length=2, max_length=50)
    id_zone: int


class LivreurUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    telephone: str | None = Field(default=None, pattern=PHONE)
    vehicule: str | None = Field(default=None, min_length=2, max_length=50)
    id_zone: int | None = None


class LivreurResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    id_zone: int
