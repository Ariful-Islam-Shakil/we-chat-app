from pydantic import BaseModel
from typing import List
from datetime import datetime
from app.utils.ai import Translated

class ChatCreate(BaseModel):
    sender_id: str
    receiver_id: str
    message: str

class GetChat(BaseModel):
    sender_id: str
    receiver_id: str
    

class ChatResponse(BaseModel):
    id: str
    sender_id: str
    receiver_id: str
    message: Translated
    timestamp: datetime
    status: str = "sent"

    model_config = {
        "from_attributes": True
    }

class ChatsResponse(BaseModel):
    messages: List[ChatResponse]