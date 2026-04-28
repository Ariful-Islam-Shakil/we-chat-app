from fastapi import APIRouter, Depends
from ..services import user_service
from ..schemas.user_schema import UserCreate, UserUpdate, UserLogin, LoginResponse, UserResponse
from ..deps.auth import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/")
async def create_user(user: UserCreate):
    return await user_service.create_user(user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, current_user: UserResponse = Depends(get_current_user)):
    return await user_service.get_user(user_id)


@router.post("/login", response_model=LoginResponse)
async def login(data: UserLogin):
    return await user_service.login_user(data.email, data.password)

@router.post("/{user_id}/friends/{friend_id}")
async def add_friend_route(user_id: str, friend_id: str, current_user: UserResponse = Depends(get_current_user)):
    return await user_service.add_friend(user_id, friend_id)

@router.get("/{user_id}/friends")
async def get_friends_route(user_id: str, current_user: UserResponse = Depends(get_current_user)):
    return await user_service.get_friends(user_id)