import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import faiss
import numpy as np
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.chunk import Chunk
from app.models.document import Document
from app.services.embedding_service import embedding_service

logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    chunk: Chunk
    score: float
    document_id: int
    filename: str


class RetrievalService:
    def __init__(self, index_dir: Path = settings.FAISS_INDEX_DIR, top_k: int = settings.TOP_K_RETRIEVAL):
        self.index_dir = index_dir
        self.top_k = top_k

    def _resolve_top_k(self, top_k: Optional[int]) -> int:
        requested = self.top_k if top_k is None else top_k
        return max(1, requested)

    def _get_candidate_documents(self, db: Session, user_id: int, document_id: Optional[int]) -> List[Document]:
        query = db.query(Document).filter(Document.user_id == user_id, Document.is_indexed.is_(True))
        if document_id is not None:
            query = query.filter(Document.id == document_id)
        return query.all()

    def _load_index(self, index_path: str) -> Optional[faiss.Index]:
        path = Path(index_path)
        if not path.is_absolute():
            path = self.index_dir / path

        if not path.exists():
            logger.warning("FAISS index not found at path: %s", path)
            return None

        return faiss.read_index(str(path))

    def search(
        self,
        db: Session,
        query: str,
        user_id: int,
        document_id: Optional[int] = None,
        top_k: Optional[int] = None,
    ) -> List[RetrievedChunk]:
        clean_query = (query or "").strip()
        if not clean_query:
            return []

        k = self._resolve_top_k(top_k)
        documents = self._get_candidate_documents(db, user_id, document_id)
        if not documents:
            return []

        query_embedding = np.asarray([embedding_service.embed_query(clean_query)], dtype="float32")
        results: List[RetrievedChunk] = []

        for document in documents:
            if not document.index_path:
                continue

            index = self._load_index(document.index_path)
            if index is None or index.ntotal == 0:
                continue

            chunks = (
                db.query(Chunk)
                .filter(Chunk.document_id == document.id)
                .order_by(Chunk.chunk_index.asc())
                .all()
            )
            if not chunks:
                continue

            local_k = min(k, index.ntotal)
            distances, indices = index.search(query_embedding, local_k)

            for distance, idx in zip(distances[0], indices[0]):
                if idx < 0 or idx >= len(chunks):
                    continue
                chunk = chunks[idx]
                results.append(
                    RetrievedChunk(
                        chunk=chunk,
                        score=float(distance),
                        document_id=document.id,
                        filename=document.filename,
                    )
                )

        results.sort(key=lambda item: item.score)
        return results[:k]

    def retrieve_chunks(
        self,
        db: Session,
        query: str,
        user_id: int,
        document_id: Optional[int] = None,
        top_k: Optional[int] = None,
    ) -> List[Chunk]:
        return [item.chunk for item in self.search(db, query, user_id, document_id=document_id, top_k=top_k)]

    def retrieve_texts(
        self,
        db: Session,
        query: str,
        user_id: int,
        document_id: Optional[int] = None,
        top_k: Optional[int] = None,
    ) -> List[str]:
        return [item.chunk.content for item in self.search(db, query, user_id, document_id=document_id, top_k=top_k)]

    def retrieve_texts_with_sources(
        self,
        db: Session,
        query: str,
        user_id: int,
        document_id: Optional[int] = None,
        top_k: Optional[int] = None,
    ) -> Tuple[List[str], List[str]]:
        matches = self.search(db, query, user_id, document_id=document_id, top_k=top_k)
        texts = [item.chunk.content for item in matches]
        sources = [f"{item.filename}#chunk-{item.chunk.chunk_index + 1}" for item in matches]
        return texts, sources


retrieval_service = RetrievalService()

