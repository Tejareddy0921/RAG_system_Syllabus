import uuid

from fastapi import APIRouter, Header, HTTPException
from passlib.context import CryptContext

from app.config import settings
from app.db.database import db
from app.model.Schemas import LoginRequest, UserRegister

router = APIRouter(prefix="/auth", tags=["Auth"])
_passwords = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/register")
async def create_user(user: UserRegister):
    email = str(user.email).lower()
    if await db.users.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="Email already exists")
    if user.role == "faculty" and user.faculty_code != settings.FACULTY_CODE:
        raise HTTPException(status_code=403, detail="Invalid faculty code")

    await db.users.insert_one({
        "name": user.name.strip(),
        "email": email,
        "password_hash": _passwords.hash(user.password),
        "role": user.role,
    })
    return {"message": "Registered successfully"}


@router.post("/login")
async def login(data: LoginRequest):
    email = str(data.email).lower()
    user = await db.users.find_one({"email": email})
    if not user or not _passwords.verify(data.password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Wrong email or password")

    session_id = uuid.uuid4().hex
    await db.sessions.insert_one({"session_id": session_id, "email": email})
    return {"session_id": session_id, "role": user["role"], "name": user["name"]}


@router.post("/logout")
async def logout(x_session_id: str | None = Header(default=None)):
    if x_session_id:
        await db.sessions.delete_one({"session_id": x_session_id})
    return {"message": "Logged out"}