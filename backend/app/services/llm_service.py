import logging
from typing import List, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self, **kwargs):
        self._available = True
        self._load_attempted = True

    def load(self):
        logger.info("MOCK: Skipping LLM load for UI preview")

    def generate_answer(self, question: str, context_chunks: Optional[List[str]] = None) -> str:
        return f"MOCK RESPONSE: You asked '{question}'. This is a placeholder response because models are currently mocked for UI preview."

llm_service = LLMService()
