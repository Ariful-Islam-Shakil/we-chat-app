from fastapi import APIRouter, Depends
from app.schemas.group_chat_schema import GroupChatCreate, AddMember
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

# Future endpoints (to be implemented)
# @router.post("/{group_id}/remove_member")
# @router.post("/{group_id}/send_message")
# @router.get("/{group_id}")
# @router.get("/{group_id}/messages")