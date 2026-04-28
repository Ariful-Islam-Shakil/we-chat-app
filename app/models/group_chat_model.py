from pydantic import BaseModel
from typing import List
from app.schemas.group_chat_schema import Member

class Group(BaseModel): 
    id: str
    name: str
    members: List[Member]  # owner included here