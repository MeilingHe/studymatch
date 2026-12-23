
import logging
from threading import BoundedSemaphore
from time import perf_counter
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import OperationalError

from studymatch.ai.agent import (
    AgentService,
    AgentResult,
    AgentError,
)
from studymatch.ai.config import AIConfigurationError
from studymatch.ai.embeddings import EmbeddingError
from studymatch.ai.llm_client import LLMError
from studymatch.schemas.ai import AIChatRequest


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ai",
    tags=["AI"],
)

MAX_CONCURRENT_AI_REQUESTS = 2

_agent_slots = BoundedSemaphore(
    MAX_CONCURRENT_AI_REQUESTS
)


def get_agent_service() -> AgentService:
    """Create an independent agent service for a request."""

    from studymatch.db.database import engine

    return AgentService(engine=engine)


@router.post(
    "/chat",
    response_model=AgentResult,
    status_code=status.HTTP_200_OK,
    summary="Ask the StudyMatch AI agent",
    responses={
        429: {"description": "Too many concurrent AI requests"},
        502: {"description": "AI execution failed"},
        503: {"description": "Required service unavailable"},
        500: {"description": "Internal server error"},
    },
)
def chat(
    request: AIChatRequest,
    agent: Annotated[
        AgentService,
        Depends(get_agent_service),
    ],
) -> AgentResult:
    """Answer a question using the StudyMatch AI agent."""

    if not _agent_slots.acquire(blocking=False):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="The AI service is busy. Please try again later.",
        )

    start_time = perf_counter()

    try:
        result = agent.run(request.message)

        logger.info(
            "AI request completed with status=%s",
            result.status,
        )

        return result

    except AIConfigurationError as exc:
        logger.error(
            "AI configuration error: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI service is not configured.",
        ) from exc

    except OperationalError as exc:
        logger.error(
            "Database unavailable: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The database is temporarily unavailable.",
        ) from exc

    except (LLMError, EmbeddingError) as exc:
        logger.error(
            "AI provider error: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider could not complete the request.",
        ) from exc

    except AgentError as exc:
        logger.error(
            "Agent execution failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI agent could not complete the request.",
        ) from exc

    except Exception as exc:
        logger.error(
            "Unexpected AI endpoint error: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected internal error occurred.",
        ) from exc

    finally:
        _agent_slots.release()

        logger.info(
            "AI request duration: %.2f seconds",
            perf_counter() - start_time,
        )
