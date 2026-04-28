from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentRead
from app.services.file_service import file_service
from app.services.indexing_service import indexing_service

router = APIRouter()


@router.post("/upload", response_model=DocumentRead)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Save file to disk
    doc_data = await file_service.save_file(file, current_user.id)

    # 2. Create database record
    db_obj = Document(
        user_id=current_user.id,
        filename=doc_data["filename"],
        file_type=doc_data["file_type"],
        file_size=doc_data["file_size"],
        file_path=doc_data["file_path"]
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)

    # 3. Start indexing in background
    background_tasks.add_task(indexing_service.index_document, db, db_obj.id)

    return db_obj


@router.get("/", response_model=List[DocumentRead])
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Document).filter(Document.user_id == current_user.id).all()


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Remove file from disk
    file_service.delete_file(document.file_path)

    # Delete from DB (cascades to chunks)
    db.delete(document)
    db.commit()
    return None
