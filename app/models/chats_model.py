from pydantic import BaseModel
from typing import List
from datetime import datetime
from app.utils.ai import Translated

class Chat(BaseModel):
    sender_id: str
    receiver_id: str
    message: Translated
    timestamp: datetime

# class Chats(BaseModel):
#     messages: List[Chat]