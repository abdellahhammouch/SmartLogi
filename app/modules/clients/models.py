from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.shared.models import PersonneMixin


class ClientExpediteur(PersonneMixin, Base):
    __tablename__ = "clients_expediteurs"

    email: Mapped[str] = mapped_column(String(254), unique=True)
