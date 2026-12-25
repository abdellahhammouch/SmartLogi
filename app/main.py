import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import SessionLocal
from app.core.exceptions import register_exception_handlers
from app.modules.auth.router import router as auth_router
from app.modules.auth.service import AuthService
from app.modules.chatbot.router import router as chatbot_router
from app.modules.clients.router import router as clients_router
from app.modules.colis.router import public_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.zones.router import router as zones_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    with SessionLocal() as db:
        AuthService(db).ensure_first_gestionnaire()
    yield


app = FastAPI(
    title="SmartLogi SDMS API",
    version="1.0.0",
    description=(
        "API de gestion et de suivi des livraisons SmartLogi au Maroc. "
        "Les rôles disponibles sont GESTIONNAIRE, LIVREUR et CLIENT_EXPEDITEUR. "
        "Pour s'authentifier, utilisez « Authorize » avec l'email et le mot de passe "
        "via `/auth/login`."
    ),
    openapi_tags=[
        {
            "name": "Authentification",
            "description": "Inscription, connexion et profil utilisateur.",
        },
        {"name": "Livreurs", "description": "Gestion des livreurs et de leurs comptes."},
        {"name": "Zones", "description": "Gestion et consultation des zones de livraison."},
        {"name": "Clients", "description": "Gestion des clients expéditeurs."},
        {"name": "Destinataires", "description": "Gestion des destinataires des colis."},
        {"name": "Colis", "description": "Création, gestion et historique des colis."},
        {"name": "Suivi public", "description": "Consultation publique du statut d'un colis."},
        {"name": "Chatbot", "description": "Questions au support automatisé SmartLogi."},
    ],
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(livreurs_router)
app.include_router(zones_router)
app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(colis_router)
app.include_router(public_router)
app.include_router(chatbot_router)


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
register_exception_handlers(app)
