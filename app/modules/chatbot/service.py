import logging

from app.modules.chatbot.client import LLMClient
from app.modules.chatbot.schemas import ChatRequest

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "Tu es l'assistant du support client de SmartLogi, société de livraison de colis "
    "au Maroc. Tu aides les expéditeurs et les destinataires : création d'une demande "
    "de livraison, étapes d'un colis (créé, collecté, en stock, en transit, livré), "
    "suivi avec le numéro de suivi, réception du colis. "
    "Tu ne connais pas l'état d'un colis précis : invite à utiliser son numéro de suivi. "
    "N'invente ni prix ni délais. Refuse poliment les sujets sans rapport avec la livraison. "
    "Réponds brièvement, dans la langue de l'utilisateur."
)


class ChatbotService:
    def __init__(self, client: LLMClient) -> None:
        self.client = client

    async def answer(self, data: ChatRequest) -> str:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages += [{"role": m.role, "content": m.content} for m in data.historique]
        messages.append({"role": "user", "content": data.message})
        reply = await self.client.chat(messages)
        logger.info("Question traitée (%s caractères)", len(data.message))
        return reply
