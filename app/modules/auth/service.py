import logging

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthenticationError, ConflictError
from app.core.passwords import hash_password, verify_password
from app.core.tokens import create_access_token
from app.modules.auth.models import Utilisateur
from app.modules.auth.repository import UtilisateurRepository
from app.modules.auth.roles import RoleUtilisateur
from app.modules.auth.schemas import CompteLivreurCreate, RegisterRequest
from app.modules.clients import mapper as client_mapper
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate
from app.modules.livreurs.service import LivreurService

logger = logging.getLogger(__name__)
DUMMY_HASH = hash_password("mot-de-passe-factice")


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = UtilisateurRepository(db)
        self.clients = ClientRepository(db)
        self.livreurs = LivreurService(db)

    def register(self, data: RegisterRequest) -> Utilisateur:
        if self.repository.get_by_email(data.email) or self.clients.get_by_email(data.email):
            raise ConflictError("Cet email est déjà utilisé")
        profil = ClientCreate(**data.model_dump(exclude={"password"}))
        client = self.clients.add(client_mapper.to_model(profil))
        utilisateur = self.repository.add(
            Utilisateur(
                email=data.email,
                mot_de_passe_hash=hash_password(data.password),
                role=RoleUtilisateur.CLIENT_EXPEDITEUR,
                id_client_expediteur=client.id,
            )
        )
        self.db.commit()
        logger.info("Compte client créé : id=%s", utilisateur.id)
        return utilisateur

    def login(self, email: str, password: str) -> str:
        utilisateur = self.repository.get_by_email(email.strip().lower())
        hash_a_verifier = utilisateur.mot_de_passe_hash if utilisateur else DUMMY_HASH
        mot_de_passe_valide = verify_password(password, hash_a_verifier)
        if utilisateur is None or not mot_de_passe_valide or not utilisateur.actif:
            logger.warning("Échec de connexion")
            raise AuthenticationError("Email ou mot de passe incorrect")
        logger.info("Connexion réussie : id=%s", utilisateur.id)
        return create_access_token(utilisateur.id, utilisateur.role.value)

    def ensure_first_gestionnaire(self) -> None:
        email = settings.first_gestionnaire_email.strip().lower()
        password = settings.first_gestionnaire_password
        if not email or not password:
            return
        if len(password) < 8:
            logger.error("FIRST_GESTIONNAIRE_PASSWORD trop court : gestionnaire non créé")
            return
        if self.repository.exists_with_role(RoleUtilisateur.GESTIONNAIRE):
            return
        if self.repository.get_by_email(email) or self.clients.get_by_email(email):
            logger.error("Email du premier gestionnaire déjà utilisé : compte non créé")
            return
        self.repository.add(
            Utilisateur(
                email=email,
                mot_de_passe_hash=hash_password(password),
                role=RoleUtilisateur.GESTIONNAIRE,
            )
        )
        self.db.commit()
        logger.warning("Premier gestionnaire créé depuis la configuration")

    def create_livreur_account(self, livreur_id: int, data: CompteLivreurCreate) -> Utilisateur:
        livreur = self.livreurs.get(livreur_id)
        if self.repository.get_by_livreur_id(livreur.id):
            raise ConflictError("Ce livreur a déjà un compte")
        if self.repository.get_by_email(data.email):
            raise ConflictError("Cet email est déjà utilisé")
        utilisateur = self.repository.add(
            Utilisateur(
                email=data.email,
                mot_de_passe_hash=hash_password(data.password),
                role=RoleUtilisateur.LIVREUR,
                id_livreur=livreur.id,
            )
        )
        self.db.commit()
        logger.info("Compte livreur créé : id=%s", utilisateur.id)
        return utilisateur
