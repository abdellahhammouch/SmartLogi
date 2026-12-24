from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.shared.models import PersonneMixin


class Destinataire(PersonneMixin, Base):
    __tablename__ = "destinataires"

    id_client_createur: Mapped[int | None] = mapped_column(
        ForeignKey("clients_expediteurs.id", ondelete="SET NULL"), index=True
    )
