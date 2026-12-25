from app.modules.clients.models import ClientExpediteur
from app.shared.repository import PersonneRepository


class ClientRepository(PersonneRepository[ClientExpediteur]):
    model = ClientExpediteur
