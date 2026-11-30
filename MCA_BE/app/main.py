from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.API.Auth import router as auth_router
from app.API.Chat import router as chat_router
from app.API.Syllabus import router as syllabus_router
from app.API.UpLoad import router as upload_router
from app.config import settings

app = FastAPI(
    title="Syllabus RAG",
    description="AI-Powered Syllabus Assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(syllabus_router)
app.include_router(upload_router)


@app.get("/")
def home():
    return {"message": "Syllabus RAG API is running"}
