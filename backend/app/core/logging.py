import logging
import sys

from app.core.config import settings


def setup_logging() -> None:
    level = logging.DEBUG if settings.DEBUG else logging.INFO

    fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    date_fmt = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=level,
        format=fmt,
        datefmt=date_fmt,
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

    # Capture Python warnings in logs
    logging.captureWarnings(True)

    # Quiet noisy third-party loggers
    for name in ("httpcore", "httpx", "faiss", "transformers", "sentence_transformers", "urllib3"):
        logging.getLogger(name).setLevel(logging.WARNING)

    # Keep uvicorn access logs at INFO regardless of debug mode
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)

    logging.getLogger(__name__).debug("Logging configured (level=%s)", logging.getLevelName(level))
