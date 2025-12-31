from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


class SignupIn(BaseModel):
    email: str
    password: str


@router.post("/signup")
async def signup(payload: SignupIn):
    """Placeholder signup: integrate with Cognito or create users in MongoDB."""
    raise HTTPException(status_code=501, detail="Signup not implemented. Configure Cognito or local auth.")


class LoginIn(BaseModel):
    email: str
    password: str


@router.post("/login")
async def login(payload: LoginIn):
    """Placeholder login: use Cognito for production; locally return JWT (future)."""
    raise HTTPException(status_code=501, detail="Login not implemented. Configure Cognito or local JWT auth.")
