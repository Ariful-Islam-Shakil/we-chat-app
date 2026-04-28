from bson import ObjectId
from fastapi import HTTPException, status
from app.config.database import db
from app.schemas.group_chat_schema import GroupChatCreate, AddMember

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