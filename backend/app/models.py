from pydantic import BaseModel, EmailStr
from typing import Optional


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str]


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: Optional[str]
