from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import Utilisateur
from app.modules.auth.roles import RoleUtilisateur


class UtilisateurRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        self.db.flush()
        return utilisateur

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, utilisateur_id)

    def get_by_email(self, email: str) -> Utilisateur | None:
        return self.db.scalar(select(Utilisateur).where(Utilisateur.email == email))

    def get_by_livreur_id(self, livreur_id: int) -> Utilisateur | None:
        return self.db.scalar(select(Utilisateur).where(Utilisateur.id_livreur == livreur_id))

    def exists_with_role(self, role: RoleUtilisateur) -> bool:
        stmt = select(Utilisateur.id).where(Utilisateur.role == role).limit(1)
        return self.db.scalar(stmt) is not None
