# test_chatbot.py
from app.core.exceptions import ExternalServiceError
from app.main import app
from app.modules.chatbot.router import get_chatbot_service
from app.modules.chatbot.service import ChatbotService


class LLMEnPanne:
    async def chat(self, messages):
        raise ExternalServiceError("indisponible")


def test_chatbot_public(anonyme):
    reponse = anonyme.post("/chatbot/messages", json={"message": "Comment suivre mon colis ?"})
    assert reponse.status_code == 200
    assert reponse.json() == {"reponse": "Réponse de test"}


def test_message_vide(anonyme):
    assert anonyme.post("/chatbot/messages", json={"message": ""}).status_code == 422


def test_message_trop_long(anonyme):
    assert anonyme.post("/chatbot/messages", json={"message": "a" * 1001}).status_code == 422


def test_llm_indisponible(anonyme):
    app.dependency_overrides[get_chatbot_service] = lambda: ChatbotService(LLMEnPanne())
    assert anonyme.post("/chatbot/messages", json={"message": "Bonjour"}).status_code == 503
