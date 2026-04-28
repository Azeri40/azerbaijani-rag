from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    #App
    APP_NAME: str = "Azerbaijani RAG"
    DEBUG: bool = False
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 1 day

    # Database
    DATABASE_URL: str

    # Storage
    UPLOAD_DIR: Path = BASE_DIR / "storage" / "uploads"
    HF_CACHE_DIR: Path = BASE_DIR / "storage" / "hf_cache"
    FAISS_INDEX_DIR: Path = BASE_DIR / "storage" / "indexes"

    # Models
    EMBEDDING_MODEL: str = "intfloat/multilingual-e5-base"
    LLM_MODEL: str = "Qwen/Qwen2.5-7B-Instruct"
    LLM_MAX_NEW_TOKENS: int = 1024
    LLM_DEVICE: str = "cpu"

    # Chunking
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 64
    TOP_K_RETRIEVAL: int = 5

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()

# Ensure dirs exist
for d in [settings.UPLOAD_DIR, settings.HF_CACHE_DIR, settings.FAISS_INDEX_DIR]:
    d.mkdir(parents=True, exist_ok= True)