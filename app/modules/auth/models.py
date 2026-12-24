from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, String, func, true
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.modules.auth.roles import RoleUtilisateur


class Utilisateur(Base):
    __tablename__ = "utilisateurs"
    __table_args__ = (
        CheckConstraint(
            "(role = 'GESTIONNAIRE' AND id_livreur IS NULL AND id_client_expediteur IS NULL)"
            " OR (role = 'LIVREUR' AND id_livreur IS NOT NULL AND id_client_expediteur IS NULL)"
            " OR (role = 'CLIENT_EXPEDITEUR' AND id_client_expediteur IS NOT NULL"
            " AND id_livreur IS NULL)",
            name="ck_utilisateur_role_profil",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[RoleUtilisateur] = mapped_column(
        Enum(RoleUtilisateur, native_enum=False, length=20)
    )
    actif: Mapped[bool] = mapped_column(server_default=true())
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="CASCADE"), unique=True
    )
    id_client_expediteur: Mapped[int | None] = mapped_column(
        ForeignKey("clients_expediteurs.id", ondelete="CASCADE"), unique=True
    )
