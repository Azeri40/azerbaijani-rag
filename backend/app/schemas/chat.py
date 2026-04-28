from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ChatRequest(BaseModel):
    message: str = Field (..., min_length=1)
    document_id: Optional[int] = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[str] = []

class MessageRead(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True
