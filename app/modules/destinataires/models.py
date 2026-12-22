from app.core.database import Base
from app.shared.models import PersonneMixin


class Destinataire(PersonneMixin, Base):
    __tablename__ = "destinataires"
