from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.core.database import get_db

app = FastAPI(title="Smart Delivery Management System")

@app.get("/health")
def health(db: Annotated[Session, Depends(get_db)]):
    return {"status": "ok"}
