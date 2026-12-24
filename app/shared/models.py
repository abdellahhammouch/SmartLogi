from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column


class PersonneMixin:
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254))
    telephone: Mapped[str] = mapped_column(String(20))
    adresse: Mapped[str] = mapped_column(String(255))
