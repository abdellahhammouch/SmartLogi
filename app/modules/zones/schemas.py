from pydantic import BaseModel, ConfigDict, Field


class ZoneCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={"examples": [{"nom": "Casablanca Centre", "code_postal": "20000"}]},
    )

    nom: str = Field(min_length=2, max_length=100)
    code_postal: str = Field(pattern=r"^[0-9]{5}$")


class ZoneResponse(BaseModel):
    id: int
    nom: str
    code_postal: str


class ZoneUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: str | None = Field(default=None, min_length=2, max_length=100)
    code_postal: str | None = Field(default=None, pattern=r"^[0-9]{5}$")
