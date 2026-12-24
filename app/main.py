import logging
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_db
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


app = FastAPI(title="Smart Delivery Management System", lifespan=lifespan)

app.include_router(auth_router)
app.include_router(livreurs_router)
app.include_router(zones_router)
app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(colis_router)
app.include_router(public_router)
app.include_router(chatbot_router)


@app.get("/health")
def health(db: Annotated[Session, Depends(get_db)]):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
register_exception_handlers(app)
