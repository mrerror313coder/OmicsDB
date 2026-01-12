from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from fastapi.security import OAuth2PasswordBearer
from typing import Optional

from ..core import security
from .. import db


router = APIRouter()


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


class SignupIn(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


@router.post("/signup")
async def signup(payload: SignupIn):
    """Create a new user (works with MongoDB if MONGODB_URI set; otherwise uses in-memory store)."""
    existing = await db.find_user_by_email(payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = security.get_password_hash(payload.password)
    user_doc = {
        "email": payload.email,
        "password": hashed,
        "full_name": payload.full_name,
    }
    created = await db.create_user(user_doc)
    return {
        "id": str(created.get("_id", created.get("email"))),
        "email": created["email"],
        "full_name": created.get("full_name"),
    }


@router.post("/login")
async def login(payload: LoginIn):
    """Authenticate and return JWT token."""
    user = await db.find_user_by_email(payload.email)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    if not security.verify_password(payload.password, user.get("password")):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    access_token = security.create_access_token(
        {"sub": user.get("email"), "id": str(user.get("_id", user.get("email")))}
    )
    return {"access_token": access_token, "token_type": "bearer"}


async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = security.decode_access_token(token)
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    user = await db.find_user_by_email(email)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user



@router.get("/me")
async def me(current_user=Depends(get_current_user)):
    return {"email": current_user.get("email"), "full_name": current_user.get("full_name")}

