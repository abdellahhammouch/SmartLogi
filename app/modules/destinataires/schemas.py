from pydantic import ConfigDict

from app.shared.schemas import PersonneCreate, PersonneResponse, PersonneUpdate


class DestinataireCreate(PersonneCreate):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "nom": "Benani",
                    "prenom": "Omar",
                    "email": "omar@example.ma",
                    "telephone": "0612345679",
                    "adresse": "5 avenue Mohammed V, Rabat",
                }
            ]
        }
    )


class DestinataireUpdate(PersonneUpdate):
    pass


class DestinataireResponse(PersonneResponse):
    pass
