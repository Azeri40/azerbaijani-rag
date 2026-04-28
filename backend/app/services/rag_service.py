import logging
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.services.llm_service import llm_service
from app.services.retrieval_service import retrieval_service

logger = logging.getLogger(__name__)


class RAGService:
    async def answer_question(
        self,
        db: Session,
        question: str,
        user_id: int,
        document_id: Optional[int] = None,
    ) -> Tuple[str, List[str]]:
        clean_question = (question or "").strip()
        if not clean_question:
            return "Please provide a question.", []

        try:
            context_chunks, sources = retrieval_service.retrieve_texts_with_sources(
                db=db,
                query=clean_question,
                user_id=user_id,
                document_id=document_id,
            )
        except Exception as exc:
            logger.exception("Retrieval failed: %s", exc)
            return "Sorry, I could not retrieve relevant context for your question.", []

        if not context_chunks:
            return (
                "I could not find relevant information in your indexed documents. "
                "Please upload/index documents or ask a more specific question.",
                [],
            )

        # Keep source order but remove duplicates in case multiple indexes return overlapping hits.
        unique_sources = list(dict.fromkeys(sources))

        try:
            answer = llm_service.generate_answer(clean_question, context_chunks=context_chunks)
        except Exception as exc:
            logger.exception("LLM generation failed: %s", exc)
            return "Sorry, I could not generate an answer right now.", unique_sources

        return answer, unique_sources


rag_service = RAGService()
