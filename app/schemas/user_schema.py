from pydantic import BaseModel, EmailStr
from typing import List, Optional

# For creating a new user
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    gender: Optional[str] = None
    image: Optional[str] = None
    field_of_interests: Optional[List[str]] = []

# For updating user
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: Optional[str] = None
    gender: Optional[str] = None
    image: Optional[str] = None
    field_of_interests: Optional[List[str]] = None

# For API response
class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    phone: str
    gender: Optional[str] = None
    image: Optional[str] = None
    field_of_interests: Optional[List[str]] = []
    friends: Optional[List[str]] = []

    model_config = {
        "from_attributes": True
    }

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    user: UserResponse
    access_token: str

class UserSearchResponse(BaseModel):
    id: str
    name: str
    email: str
    image: Optional[str] = None