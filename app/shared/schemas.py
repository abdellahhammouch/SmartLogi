from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

PHONE = r"^0[5-7][0-9]{8}$"


class PersonneCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(pattern=PHONE)
    adresse: str = Field(min_length=5, max_length=255)

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()


class PersonneUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, pattern=PHONE)
    adresse: str | None = Field(default=None, min_length=5, max_length=255)

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str | None) -> str | None:
        return value.lower() if value else None


class PersonneResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: str
    telephone: str
    adresse: str
