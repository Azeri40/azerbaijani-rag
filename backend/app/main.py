import os
os.environ["HF_HOME"] = str(__import__("app.core.config", fromlist = ["settings"]).settings.HF_CACHE_DIR)

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings, BASE_DIR
from app.core.logging import setup_logging
from app.api import auth, chat, documents, pages

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: optionally load embedding model (can be skipped for UI smoke testing)
    skip_embedding = os.getenv("SKIP_EMBEDDING_ON_STARTUP", "false").lower() in {"1", "true", "yes"}
    if not skip_embedding:
        from app.services.embedding_service import embedding_service
        embedding_service.load()
    yield
    # Shutdown: nothing needed

def create_app() -> FastAPI:
    setup_logging()

    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],

    )

    # Static files
    app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name = "static")
    # Routers
    app.include_router(pages.router)     #HTML pages (Jinja2)
    app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
    app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
    app.include_router(chat.router, prefix =  "/api/chat", tags=["chat"])

    return app

app = create_app()