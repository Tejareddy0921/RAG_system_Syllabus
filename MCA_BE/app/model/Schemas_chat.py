from typing import Optional

from pydantic import BaseModel, Field


class Source(BaseModel):
    semester: Optional[str] = None
    subject: Optional[str] = None
    page: Optional[int] = None
    snippet: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    semester: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = Field(default_factory=list)
    
