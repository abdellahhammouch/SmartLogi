from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.validation import IdField
from app.modules.colis.statuts import PrioriteColis, StatutColis


class SchemaEntree(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class ColisCreate(SchemaEntree):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "description": "Documents",
                    "poids": 1.5,
                    "priorite": "normale",
                    "ville_destination": "Casablanca",
                    "id_destinataire": 1,
                    "id_zone": 1,
                }
            ]
        },
    )
    description: str = Field(min_length=3, max_length=500)
    poids: float = Field(gt=0, le=1000)
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(min_length=2, max_length=100)
    id_client_expediteur: IdField | None = None
    id_destinataire: IdField
    id_zone: IdField


class ColisUpdate(SchemaEntree):
    description: str | None = Field(default=None, min_length=3, max_length=500)
    poids: float | None = Field(default=None, gt=0, le=1000)
    priorite: PrioriteColis | None = None
    ville_destination: str | None = Field(default=None, min_length=2, max_length=100)
    id_destinataire: IdField | None = None
    id_zone: IdField | None = None


class Affectation(SchemaEntree):
    id_livreur: IdField


class ChangementStatut(SchemaEntree):
    statut: StatutColis
    commentaire: str | None = Field(default=None, max_length=500)
    preuve_livraison: str | None = Field(default=None, min_length=3, max_length=255)


class ColisResponse(BaseModel):
    id: int
    numero_suivi: str
    description: str
    poids: float
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    preuve_livraison: str | None
    date_creation: datetime
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int
    id_livreur: int | None


class HistoriqueResponse(BaseModel):
    statut: StatutColis
    date_changement: datetime
    commentaire: str | None


class StatutPublicResponse(BaseModel):
    statut: StatutColis
    derniere_mise_a_jour: datetime
    ville_destination: str
