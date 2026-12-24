from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurCreate, LivreurResponse, LivreurUpdate


def to_model(data: LivreurCreate) -> Livreur:
    return Livreur(
        nom=data.nom,
        prenom=data.prenom,
        telephone=data.telephone,
        vehicule=data.vehicule,
        id_zone=data.id_zone,
    )


def to_response(livreur: Livreur) -> LivreurResponse:
    return LivreurResponse(
        id=livreur.id,
        nom=livreur.nom,
        prenom=livreur.prenom,
        telephone=livreur.telephone,
        vehicule=livreur.vehicule,
        id_zone=livreur.id_zone,
    )


def apply_update(livreur: Livreur, data: LivreurUpdate) -> None:
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(livreur, field, value)
