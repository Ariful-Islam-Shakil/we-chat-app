from bson import ObjectId
from fastapi import HTTPException, status
from app.config.database import db
from app.schemas.group_chat_schema import (
    GroupChatCreate, AddMember, GroupResponse, 
    GroupMessageCreate, GroupMessageResponse, GroupMessagesResponse
)
from app.utils.ai import translate_text
from datetime import datetime, timezone

# -------------------------
# Create group
# -------------------------
async def create_group(group_data: GroupChatCreate):
    members = [{"user_id": group_data.owner_id, "role": "owner"}]
    
    for user_id in group_data.members:
        if user_id != group_data.owner_id:
            members.append({"user_id": user_id, "role": "member"})

    group = {
        "name": group_data.name,
        "members": members
    }

    result = await db.groups.insert_one(group)
    group["id"] = str(result.inserted_id)
    group.pop("_id", None)

    return group


# -------------------------
# Add member to group
# -------------------------
async def add_member(add_member_data: AddMember):
    # Use ObjectId for MongoDB lookups
    group_id = ObjectId(add_member_data.group_id)
    
    # Check group exists
    group = await db.groups.find_one({"_id": group_id})
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group not found")

    # Check requester is admin/owner
    requester = next(
        (m for m in group["members"] if m["user_id"] == add_member_data.user_id),
        None
    )

    if not requester or requester["role"] not in ["owner", "admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to add members")

    # Prevent duplicate member
    is_already_member = any(m["user_id"] == add_member_data.member_id for m in group["members"])
    if is_already_member:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already in group")

    new_member = {
        "user_id": add_member_data.member_id,
        "role": add_member_data.role
    }

    # Atomic update
    await db.groups.update_one(
        {"_id": group_id},
        {"$push": {"members": new_member}}
    )

    return {"message": "Member added successfully"}


# -------------------------
# Get group details
# -------------------------
async def get_group_details(group_id: str) -> GroupResponse:
    group = await db.groups.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group not found")
    
    group["id"] = str(group.pop("_id"))
    return GroupResponse(**group)


# -------------------------
# Get all groups of a user
# -------------------------
async def get_user_groups(user_id: str) -> list[GroupResponse]:
    cursor = db.groups.find({"members.user_id": user_id})
    groups = []
    async for group in cursor:
        group["id"] = str(group.pop("_id"))
        groups.append(GroupResponse(**group))
    return groups


# -------------------------
# Send group message
# -------------------------
async def send_group_message(message_data: GroupMessageCreate) -> GroupMessageResponse:
    # Check group exists
    group = await db.groups.find_one({"_id": ObjectId(message_data.group_id)})
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group not found")
    
    # Check sender is in group
    is_member = any(m["user_id"] == message_data.sender_id for m in group["members"])
    if not is_member:
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User not in group")

    # Translate
    translated = translate_text(message_data.message)
    
    message_dict = {
        "group_id": message_data.group_id,
        "sender_id": message_data.sender_id,
        "message": translated.model_dump(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "sent"
    }
    
    result = await db.group_messages.insert_one(message_dict)
    message_dict["id"] = str(result.inserted_id)
    
    return GroupMessageResponse(**message_dict)


# -------------------------
# Get group messages
# -------------------------
async def get_group_messages(group_id: str) -> GroupMessagesResponse:
    cursor = db.group_messages.find({"group_id": group_id}).sort("timestamp", 1)
    messages = []
    async for msg in cursor:
        msg["id"] = str(msg.pop("_id"))
        # Ensure timestamp exists, fallback to ObjectId generation time if missing
        if "timestamp" not in msg:
            msg["timestamp"] = ObjectId(msg["id"]).generation_time
        
        if isinstance(msg["timestamp"], datetime):
            msg["timestamp"] = msg["timestamp"].isoformat()
            
        messages.append(GroupMessageResponse(**msg))
    return GroupMessagesResponse(messages=messages)