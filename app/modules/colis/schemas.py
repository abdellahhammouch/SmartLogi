from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.colis.statuts import PrioriteColis, StatutColis


class SchemaEntree(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class ColisCreate(SchemaEntree):
    description: str = Field(min_length=3, max_length=500)
    poids: float = Field(gt=0, le=1000)
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(min_length=2, max_length=100)
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int


class ColisUpdate(SchemaEntree):
    description: str | None = Field(default=None, min_length=3, max_length=500)
    poids: float | None = Field(default=None, gt=0, le=1000)
    priorite: PrioriteColis | None = None
    ville_destination: str | None = Field(default=None, min_length=2, max_length=100)
    id_destinataire: int | None = None
    id_zone: int | None = None


class Affectation(SchemaEntree):
    id_livreur: int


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


class EtapeSuivi(BaseModel):
    statut: StatutColis
    date_changement: datetime


class SuiviResponse(BaseModel):
    numero_suivi: str
    statut: StatutColis
    ville_destination: str
    historique: list[EtapeSuivi]