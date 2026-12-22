from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError
from app.modules.auth.models import Utilisateur
from app.modules.auth.roles import RoleUtilisateur
from app.modules.colis.repository import ColisRepository
from app.modules.destinataires import mapper
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate
from app.shared.service import PersonneService


class DestinataireService(PersonneService[Destinataire]):
    label = "Destinataire"

    def __init__(self, db: Session) -> None:
        super().__init__(db, DestinataireRepository(db))
        self.colis = ColisRepository(db)

    def create(self, data: DestinataireCreate, user: Utilisateur) -> Destinataire:
        return self.add(mapper.to_model(data))

    def get_for_user(self, destinataire_id: int, user: Utilisateur) -> Destinataire:
        destinataire = self.get(destinataire_id)
        if user.role == RoleUtilisateur.CLIENT_EXPEDITEUR and (
            user.id_client_expediteur is None
            or not self.colis.exists_for_client_and_destinataire(
                user.id_client_expediteur, destinataire_id
            )
        ):
            raise ForbiddenError("Ce destinataire n'est lié à aucun de vos colis")
        return destinataire
