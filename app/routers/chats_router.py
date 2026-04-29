from fastapi import APIRouter, Depends
from app.services import chat_service
from app.schemas.chats_schema import ChatCreate, ChatResponse, GetChat, ChatSummary
from app.deps.auth import get_current_user
from typing import List

router = APIRouter(prefix="/chats", tags=["Chats"], dependencies=[Depends(get_current_user)])

@router.post("/")
async def create_chat(chat: ChatCreate):
    return await chat_service.create_chat(chat)

@router.get("/{user_id}", response_model=List[ChatSummary])
async def get_user_chats(user_id: str):
    return await chat_service.get_user_conversations(user_id)

@router.get("/{sender_id}/{receiver_id}")
async def get_chats(sender_id: str, receiver_id: str):
    return await chat_service.get_chats(sender_id, receiver_id)