from pydantic import BaseModel
from typing import List, Literal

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