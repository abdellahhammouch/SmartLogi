from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.modules.clients import mapper
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate
from app.shared.schemas import PersonneUpdate
from app.shared.service import PersonneService


class ClientService(PersonneService[ClientExpediteur]):
    label = "Client"

    def __init__(self, db: Session) -> None:
        super().__init__(db, ClientRepository(db))

    def create(self, data: ClientCreate) -> ClientExpediteur:
        self._check_email_free(data.email)
        return self.add(mapper.to_model(data))

    def update(self, client_id: int, data: PersonneUpdate) -> ClientExpediteur:
        if data.email and data.email != self.get(client_id).email:
            self._check_email_free(data.email)
        return super().update(client_id, data)

    def _check_email_free(self, email: str) -> None:
        if self.repository.get_by_email(email):
            raise ConflictError("Cet email est déjà utilisé")
