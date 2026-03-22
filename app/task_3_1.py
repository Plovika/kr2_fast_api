from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, EmailStr, Field

router = APIRouter()


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: Optional[int] = Field(default=None, gt=0)
    is_subscribed: Optional[bool] = None


@router.post("/create_user")
def create_user(user: UserCreate):
    return user.model_dump()