import logging
from typing import List
# from sentence_transformers import SentenceTransformer
from app.core.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        self.device = settings.LLM_DEVICE
        self._model = None

    def load(self):
        """MOCKED for UI Preview"""
        logger.info("MOCK: Skipping embedding model load for UI preview")
        self._model = "MOCKED"

    def embed_text(self, text: str) -> List[float]:
        return [0.1] * 384 # Mock vector

    def embed_query(self, query: str) -> List[float]:
        return [0.1] * 384 # Mock vector

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [[0.1] * 384 for _ in texts]

embedding_service = EmbeddingService()
