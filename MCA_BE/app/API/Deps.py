from fastapi import Header, HTTPException, Depends
from app.db.database import db

async def get_current_user(x_session_id: str = Header(None)):
    if not x_session_id:
        raise HTTPException(401, "Not logged in")
    session = await db.sessions.find_one({"session_id": x_session_id})
    if not session:
        raise HTTPException(401, "Session expired")
    return await db.users.find_one({"email": session["email"]})

def require_role(role: str):
    async def checker(user=Depends(get_current_user)):
        if user["role"] != role:
            raise HTTPException(403, "Not allowed")
        return user
    return checker