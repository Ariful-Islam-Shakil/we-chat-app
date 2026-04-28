from fastapi import APIRouter, Depends
from app.schemas.group_chat_schema import (
    GroupChatCreate, AddMember, GroupResponse, 
    GroupMessageCreate, GroupMessageResponse, GroupMessagesResponse
)
from app.services import group_chat_service
from app.deps.auth import get_current_user

router = APIRouter(prefix="/group_chats", tags=["Group Chats"], dependencies=[Depends(get_current_user)])

@router.post("/")
async def create_group(group_data: GroupChatCreate):
    """Create a new group chat."""
    return await group_chat_service.create_group(group_data)

@router.post("/add_member")
async def add_member(add_member_data: AddMember):
    """Add a member to an existing group chat."""
    return await group_chat_service.add_member(add_member_data)

@router.get("/{group_id}", response_model=GroupResponse)
async def get_group_details(group_id: str):
    """Get details of a specific group chat."""
    return await group_chat_service.get_group_details(group_id)

@router.post("/messages", response_model=GroupMessageResponse)
async def send_group_message(message_data: GroupMessageCreate):
    """Send a message to a group chat."""
    return await group_chat_service.send_group_message(message_data)

@router.get("/{group_id}/messages", response_model=GroupMessagesResponse)
async def get_group_messages(group_id: str):
    """Get all messages from a group chat."""
    return await group_chat_service.get_group_messages(group_id)