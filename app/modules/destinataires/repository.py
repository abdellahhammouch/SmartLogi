from app.modules.destinataires.models import Destinataire
from app.shared.repository import PersonneRepository


class DestinataireRepository(PersonneRepository[Destinataire]):
    model = Destinataire
