from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireResponse


def to_model(data: DestinataireCreate) -> Destinataire:
    return Destinataire(
        nom=data.nom,
        prenom=data.prenom,
        email=data.email,
        telephone=data.telephone,
        adresse=data.adresse,
    )


def to_response(d: Destinataire) -> DestinataireResponse:
    return DestinataireResponse(
        id=d.id,
        nom=d.nom,
        prenom=d.prenom,
        email=d.email,
        telephone=d.telephone,
        adresse=d.adresse,
    )
