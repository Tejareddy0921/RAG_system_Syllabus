from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool


from app.db.database import db
from app.API.Deps import get_current_user
from app.model.Schemas_chat import ChatRequest,ChatResponse
from app.Services.rag_pipeline import answer_question

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest, user=Depends(get_current_user)):
    """Ask a question about the syllabus (any logged-in user)."""
    question = req.question.strip()
    if not question:
        raise HTTPException(400, "Question cannot be empty")
 
    # answer_question is a normal (blocking) function, so run it in a thread
    # to avoid freezing the FastAPI event loop while Groq responds.
    try:
        result = await run_in_threadpool(answer_question, question, req.semester)
    except Exception as e:
        raise HTTPException(500, f"Failed to generate answer: {e}")
 
    answer = result["answer"]
    sources = result.get("sources", [])   # e.g. [{"subject": "DBMS", "page": 3, "semester": "sem2"}]
 
    # Save chat history per user
    await db.chats.insert_one({
        "email": user["email"],
        "role": user["role"],
        "semester": req.semester,
        "question": question,
        "answer": answer,
        "sources": sources,
        "created_at": datetime.now(timezone.utc),
    })
 
    return ChatResponse(answer=answer, sources=sources)
 
 
@router.get("/history")
async def get_history(limit: int = 50, user=Depends(get_current_user)):
    """Return only the logged-in user's chat history (newest first)."""
    cursor = (
        db.chats.find({"email": user["email"]}, {"_id": 0, "email": 0})
        .sort("created_at", -1)
        .limit(limit)
    )
    return await cursor.to_list(length=limit)
 
 
@router.delete("/history")
async def clear_history(user=Depends(get_current_user)):
    """Delete the logged-in user's chat history."""
    result = await db.chats.delete_many({"email": user["email"]})
    return {"deleted": result.deleted_count}
 
