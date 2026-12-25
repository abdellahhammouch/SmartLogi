from pydantic import ConfigDict

from app.shared.schemas import PersonneCreate, PersonneResponse, PersonneUpdate


class ClientCreate(PersonneCreate):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "nom": "Tazi",
                    "prenom": "Sara",
                    "email": "sara@example.ma",
                    "telephone": "0612345678",
                    "adresse": "12 rue Hassan II, Casablanca",
                }
            ]
        }
    )


class ClientUpdate(PersonneUpdate):
    pass


class ClientResponse(PersonneResponse):
    pass
