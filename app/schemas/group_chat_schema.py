from pydantic import BaseModel
from typing import List, Literal
from datetime import datetime
from app.utils.ai import Translated

class Member(BaseModel):
    user_id: str
    role: Literal["owner", "admin", "member"] = "member"

class GroupChatCreate(BaseModel):
    name: str
    owner_id: str   # simpler
    members: List[str] = []  # list of user_ids

class AddMember(BaseModel):
    group_id: str
    user_id: str        # who is adding
    member_id: str      # who is being added
    role: Literal["owner", "admin", "member"] = "member"

class GroupResponse(BaseModel):
    id: str
    name: str
    members: List[Member]

class GroupMessageCreate(BaseModel):
    group_id: str
    sender_id: str
    message: str

class GroupMessageResponse(BaseModel):
    id: str
    sender_id: str
    message: Translated
    timestamp: datetime
    status: str = "sent"

class GroupMessagesResponse(BaseModel):
    messages: List[GroupMessageResponse]