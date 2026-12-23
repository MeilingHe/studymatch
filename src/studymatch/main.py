import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from studymatch.api.health import router as health_router
from studymatch.api.programs import router as programs_router
from studymatch.api.universities import router as universities_router
from studymatch.api.ai import router as ai_router
from studymatch.core.config import get_settings
from studymatch.core.logging_config import configure_logging
from studymatch.core.middleware import log_requests
from studymatch.core.exceptions import (
    database_unavailable_handler,
    database_error_handler,
    unexpected_error_handler,
)


settings = get_settings()

configure_logging()
logger = logging.getLogger(__name__)


app = FastAPI(
    title=f"{settings.app_name} API",
    version="0.1.0",
    debug=False,
)

logger.info("%s API initialized", settings.app_name)


app.add_exception_handler(
    OperationalError,
    database_unavailable_handler,
)

app.add_exception_handler(
    SQLAlchemyError,
    database_error_handler,
)

app.add_exception_handler(
    Exception,
    unexpected_error_handler,
)


app.middleware("http")(log_requests)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(health_router)


app.include_router(
    programs_router,
    prefix="/api/v1",
)


app.include_router(
    universities_router,
    prefix="/api/v1",
)

app.include_router(
    ai_router,
    prefix="/api/v1",
)


@app.get("/")
def root():
    return {"message": "StudyMatch API is running"}