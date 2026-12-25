from typing import Any

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    detail: str


ERROR_DESCRIPTIONS = {
    401: "Authentification requise ou identifiants invalides.",
    403: "Droits insuffisants ou ressource appartenant à un autre utilisateur.",
    404: "Ressource introuvable.",
    409: "Conflit avec les données existantes ou l'état courant.",
    503: "Service externe indisponible.",
}


def error_responses(*codes: int) -> dict[int | str, dict[str, Any]]:
    return {
        code: {"model": ErrorResponse, "description": ERROR_DESCRIPTIONS[code]} for code in codes
    }
