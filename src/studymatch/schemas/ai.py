from pydantic import BaseModel, ConfigDict, Field


class AIChatRequest(BaseModel):
    """Request body for the StudyMatch AI chat API."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        strict=True,
    )

    message: str = Field(
        min_length=1,
        max_length=2000,
        description="Natural-language question for the AI agent.",
        examples=[
            "Compare the Informatics master's programs "
            "at TUM and RWTH Aachen."
        ],
    )