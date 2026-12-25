import secrets
import string
from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.modules.colis.statuts import PrioriteColis, StatutColis


def generer_numero_suivi() -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "SL-" + "".join(secrets.choice(alphabet) for _ in range(10))


def _enum(enum_cls: type[StrEnum]) -> Enum:
    return Enum(
        enum_cls, native_enum=False, length=20, values_callable=lambda e: [item.value for item in e]
    )


class Colis(Base):
    __tablename__ = "colis"
    __table_args__ = (
        CheckConstraint(
            "statut <> 'livre' OR preuve_livraison IS NOT NULL", name="ck_colis_preuve_livraison"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    numero_suivi: Mapped[str] = mapped_column(String(13), unique=True, default=generer_numero_suivi)
    description: Mapped[str] = mapped_column(String(500))
    poids: Mapped[float]
    statut: Mapped[StatutColis] = mapped_column(
        _enum(StatutColis), default=StatutColis.CREE, index=True
    )
    priorite: Mapped[PrioriteColis] = mapped_column(
        _enum(PrioriteColis), default=PrioriteColis.NORMALE
    )
    ville_destination: Mapped[str] = mapped_column(String(100), index=True)
    preuve_livraison: Mapped[str | None] = mapped_column(String(255))
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    id_client_expediteur: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"), index=True
    )
    id_destinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id", ondelete="RESTRICT"), index=True
    )
    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id", ondelete="RESTRICT"), index=True)
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="RESTRICT"), index=True
    )


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraisons"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"), index=True)
    statut: Mapped[StatutColis] = mapped_column(_enum(StatutColis))
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    commentaire: Mapped[str | None] = mapped_column(String(500))
