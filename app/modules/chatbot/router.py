from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.openapi import error_responses
from app.modules.chatbot.client import LLMClient
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


def get_chatbot_service() -> ChatbotService:
    return ChatbotService(LLMClient())


@router.post(
    "/messages",
    summary="Interroger le chatbot",
    description="Transmet une question de support à l'assistant SmartLogi. Route publique.",
    responses=error_responses(503),
)
async def ask_chatbot(
    data: ChatRequest, service: Annotated[ChatbotService, Depends(get_chatbot_service)]
) -> ChatResponse:
    return ChatResponse(reponse=await service.answer(data))
