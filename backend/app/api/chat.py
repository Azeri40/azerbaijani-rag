from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.api.deps import get_current_user
from app.schemas.chat import ChatRequest, ChatResponse, MessageRead
from app.models.user import User
from app.models.chat import ChatMessage
from app.services.rag_service import rag_service

router = APIRouter()


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Save user message to history
    user_msg = ChatMessage(
        user_id=current_user.id,
        role="user",
        content=request.message,
        document_id=request.document_id
    )
    db.add(user_msg)

    # 2. Get answer from RAG service
    # Note: rag_service needs to be implemented
    answer, sources = await rag_service.answer_question(
        db,
        question=request.message,
        user_id=current_user.id,
        document_id=request.document_id
    )

    # 3. Save assistant message to history
    assistant_msg = ChatMessage(
        user_id=current_user.id,
        role="assistant",
        content=answer,
        document_id=request.document_id
    )
    db.add(assistant_msg)
    db.commit()

    return ChatResponse(answer=answer, sources=sources)


@router.get("/history", response_model=List[MessageRead])
def get_chat_history(
    document_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id)
    if document_id:
        query = query.filter(ChatMessage.document_id == document_id)

    return query.order_by(ChatMessage.created_at.asc()).all()
