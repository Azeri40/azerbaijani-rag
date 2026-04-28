from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class DocumentRead(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    is_indexed: bool
    created_at: datetime

    class Config:
        from_attributes = True

class DocumentUpdate(BaseModel):
    filename: Optional[str] = None
