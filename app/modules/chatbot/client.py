import logging

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceError

logger = logging.getLogger(__name__)


class LLMClient:
    async def chat(self, messages: list[dict[str, str]]) -> str:
        headers = {}
        if settings.llm_api_key:
            headers["Authorization"] = f"Bearer {settings.llm_api_key}"
        payload = {
            "model": settings.llm_model,
            "messages": messages,
            "max_tokens": 512,
            "temperature": 0.3,
        }
        try:
            async with httpx.AsyncClient(
                base_url=settings.llm_api_url, timeout=settings.llm_timeout_seconds
            ) as http:
                response = await http.post("chat/completions", json=payload, headers=headers)
                response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        except httpx.TimeoutException as exc:
            logger.error("Délai dépassé en appelant le LLM")
            raise ExternalServiceError("Le service de chat met trop de temps à répondre") from exc
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
            logger.error("Erreur en appelant le LLM : %s", type(exc).__name__)
            raise ExternalServiceError("Le service de chat est indisponible") from exc
