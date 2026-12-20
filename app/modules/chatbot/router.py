from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import require_api_key
from app.modules.chatbot.client import LLMClient
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"], dependencies=[Depends(require_api_key)])


def get_chatbot_service() -> ChatbotService:
    return ChatbotService(LLMClient())


@router.post("/messages")
async def ask_chatbot(
    data: ChatRequest, service: Annotated[ChatbotService, Depends(get_chatbot_service)]
) -> ChatResponse:
    return ChatResponse(reponse=await service.answer(data))