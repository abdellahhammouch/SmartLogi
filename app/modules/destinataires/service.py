from sqlalchemy.orm import Session

from app.modules.destinataires import mapper
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate
from app.shared.service import PersonneService


class DestinataireService(PersonneService[Destinataire]):
    label = "Destinataire"

    def __init__(self, db: Session) -> None:
        super().__init__(db, DestinataireRepository(db))

    def create(self, data: DestinataireCreate) -> Destinataire:
        return self.add(mapper.to_model(data))