from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.modules.zones.router import router as zones_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.clients.router import router as clients_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.colis.router import router as colis_router, suivi_router
from app.modules.chatbot.router import router as chatbot_router


from app.core.database import get_db

import logging

from app.core.exceptions import register_exception_handlers



app = FastAPI(title="Smart Delivery Management System")

app.include_router(livreurs_router)
app.include_router(zones_router)
app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(colis_router)
app.include_router(suivi_router)
app.include_router(chatbot_router)


@app.get("/health")
def health(db: Annotated[Session, Depends(get_db)]):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

register_exception_handlers(app)