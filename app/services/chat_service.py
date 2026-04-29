from app.config.database import db
from app.schemas.chats_schema import ChatCreate, ChatResponse, ChatsResponse
from bson import ObjectId
from app.utils.ai import translate_text
from datetime import datetime, timezone
from fastapi import HTTPException, status

# -------------------------
# Create chat message
# -------------------------
async def create_chat(chat_data: ChatCreate) -> ChatResponse:
    # Check if sender exists
    sender = await db.users.find_one({"_id": ObjectId(chat_data.sender_id), "is_deleted": False})
    if not sender:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sender not found")

    # Check if receiver exists
    receiver = await db.users.find_one({"_id": ObjectId(chat_data.receiver_id), "is_deleted": False})
    if not receiver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Receiver not found")

    chat_dict = chat_data.model_dump()

    # Translate message (optional/automatic)
    translated = translate_text(chat_data.message)
    chat_dict["message"] = translated.model_dump()

    # Add metadata
    chat_dict["timestamp"] = datetime.now(timezone.utc).isoformat()
    chat_dict["status"] = "sent"

    # Insert into DB
    result = await db.chats.insert_one(chat_dict)
    chat_dict["id"] = str(result.inserted_id)

    return ChatResponse(**chat_dict)


# -------------------------
# Get chats between two users
# -------------------------
async def get_chats(sender_id: str, receiver_id: str) -> ChatsResponse:
    cursor = db.chats.find({
        "$or": [
            {"sender_id": sender_id, "receiver_id": receiver_id},
            {"sender_id": receiver_id, "receiver_id": sender_id}
        ]
    }).sort("timestamp", 1)

    chats = []
    async for chat in cursor:
        chat["id"] = str(chat.pop("_id"))
        # Ensure timestamp exists, fallback to ObjectId generation time if missing
        if "timestamp" not in chat:
            chat["timestamp"] = ObjectId(chat["id"]).generation_time
        
        if isinstance(chat["timestamp"], datetime):
            chat["timestamp"] = chat["timestamp"].isoformat()
            
        chats.append(ChatResponse(**chat))

    return ChatsResponse(messages=chats)


# -------------------------
# Get user's conversation list
# -------------------------
async def get_user_conversations(user_id: str) -> list:
    pipeline = [
        {
            "$match": {
                "$or": [
                    {"sender_id": user_id},
                    {"receiver_id": user_id}
                ]
            }
        },
        {
            "$sort": {"timestamp": -1}
        },
        {
            "$group": {
                "_id": {
                    "$cond": [
                        {"$eq": ["$sender_id", user_id]},
                        "$receiver_id",
                        "$sender_id"
                    ]
                },
                "last_message": {"$first": "$$ROOT"}
            }
        }
    ]

    cursor = db.chats.aggregate(pipeline)
    summaries = []

    async for doc in cursor:
        other_user_id = doc["_id"]
        last_msg_doc = doc["last_message"]

        # Fetch other user details
        other_user = await db.users.find_one({"_id": ObjectId(other_user_id)})
        if not other_user:
            continue

        summaries.append({
            "user": {
                "id": str(other_user["_id"]),
                "name": other_user.get("name", "Unknown"),
                "image": other_user.get("image")
            },
            "last_message": {
                "text": last_msg_doc["message"]["en"], # Assuming 'en' exists based on Translated schema
                "timestamp": last_msg_doc.get("timestamp")
            }
        })

    return summaries