from app.config.database import db
from app.models.user_model import UserModel
from app.schemas.user_schema import UserCreate, UserUpdate, UserResponse
from bson import ObjectId
from fastapi import HTTPException, status
from app.utils.hash import hash_password, verify_password
from app.utils.auth import create_access_token



# -------------------------
# Helper: Format user for response
# -------------------------
def format_user(user: dict) -> UserResponse:
    user["id"] = str(user.pop("_id"))
    user.pop("password", None)
    return UserResponse(**user)


# -------------------------
# Create user
# -------------------------
async def create_user(user_data: UserCreate) -> UserResponse:
    user_dict = user_data.model_dump()
    user_dict["password"] = hash_password(user_dict["password"])
    user_dict["friends"] = []
    user_dict["is_deleted"] = False
    result = await db.users.insert_one(user_dict)
    user_dict["_id"] = result.inserted_id
    return format_user(user_dict)


# -------------------------
# Get user
# -------------------------
async def get_user(user_id: str) -> UserResponse:
    user = await db.users.find_one({"_id": ObjectId(user_id), "is_deleted": False})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return format_user(user)


# -------------------------
# Update user
# -------------------------
async def update_user(user_id: str, update_data: UserUpdate) -> UserResponse:
    update_dict = update_data.model_dump(exclude_unset=True)
    if "password" in update_dict:
        update_dict["password"] = hash_password(update_dict["password"])
    result = await db.users.update_one(
        {"_id": ObjectId(user_id), "is_deleted": False},
        {"$set": update_dict}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found or no changes")
    return await get_user(user_id)


# -------------------------
# Delete user (soft delete)
# -------------------------
async def delete_user(user_id: str):
    result = await db.users.update_one(
        {"_id": ObjectId(user_id), "is_deleted": False},
        {"$set": {"is_deleted": True}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return {"message": "User deleted successfully"}


# -------------------------
# Login user
# -------------------------
async def login_user(email: str, password: str) -> dict:
    user = await db.users.find_one({"email": email, "is_deleted": False})
    if not user or not verify_password(password, user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    
    formatted_user = format_user(user)
    access_token = create_access_token(subject=formatted_user.id)
    
    return {
        "user": formatted_user,
        "access_token": access_token
    }


# -------------------------
# Add friend
# -------------------------
async def add_friend(user_id: str, friend_id: str):
    if user_id == friend_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot add self as friend")

    user = await db.users.find_one({"_id": ObjectId(user_id), "is_deleted": False})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    friend = await db.users.find_one({"_id": ObjectId(friend_id), "is_deleted": False})
    if not friend:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Friend user not found")

    await db.users.update_one({"_id": ObjectId(user_id)}, {"$addToSet": {"friends": friend_id}})
    await db.users.update_one({"_id": ObjectId(friend_id)}, {"$addToSet": {"friends": user_id}})
    return {"message": "Friend added successfully"}


# -------------------------
# Get friends
# -------------------------
async def get_friends(user_id: str) -> list[UserResponse]:
    user = await db.users.find_one({"_id": ObjectId(user_id), "is_deleted": False})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    friend_ids = [ObjectId(fid) for fid in user.get("friends", [])]
    if not friend_ids:
        return []

    friends_cursor = db.users.find({"_id": {"$in": friend_ids}, "is_deleted": False})
    return [format_user(f) async for f in friends_cursor]

# -------------------------
# Search users
# -------------------------
async def search_users(query: str, current_user_id: str) -> list[dict]:
    search_filter = {
        "$and": [
            {"_id": {"$ne": ObjectId(current_user_id)}},
            {"is_deleted": False},
            {
                "$or": [
                    {"name": {"$regex": query, "$options": "i"}},
                    {"email": {"$regex": query, "$options": "i"}}
                ]
            }
        ]
    }
    
    cursor = db.users.find(search_filter)
    users = []
    async for user in cursor:
        users.append({
            "id": str(user["_id"]),
            "name": user.get("name"),
            "email": user.get("email"),
            "image": user.get("image")
        })
    return users