
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    ValidationError,
    field_validator,
)
from sqlalchemy import bindparam, text
from sqlalchemy.engine import Engine

from studymatch.ai.retriever import Retriever


def function_tool(
    name: str,
    description: str,
    properties: dict,
) -> dict:
    """Construct a strict OpenAI function tool."""

    return {
        "type": "function",
        "name": name,
        "description": description,
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": list(properties),
            "additionalProperties": False,
        },
    }


TOOL_DEFINITIONS = [
    function_tool(
        "search_programs",
        (
            "Search StudyMatch master's programs using "
            "program name, university and language filters. "
            "Use null for filters that are not needed."
        ),
        {
            "search": {
                "type": ["string", "null"],
                "description": "Program name or search term.",
            },
            "university": {
                "type": ["string", "null"],
                "description": "University name or abbreviation.",
            },
            "language": {
                "type": ["string", "null"],
                "description": "Teaching language.",
            },
            "limit": {
                "type": "integer",
                "description": "Maximum results, from 1 to 20.",
            },
        },
    ),

    function_tool(
        "get_program_details",
        "Retrieve structured information for one program.",
        {
            "program_id": {
                "type": "integer",
                "description": "Existing StudyMatch program ID.",
            },
        },
    ),

    function_tool(
        "compare_programs",
        "Compare two or three existing master's programs.",
        {
            "program_ids": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "Two or three distinct program IDs.",
            },
        },
    ),

    function_tool(
        "retrieve_knowledge",
        (
            "Retrieve source-backed knowledge about admission "
            "requirements, applications, language certificates "
            "or curriculum. Use a known program ID when possible."
        ),
        {
            "question": {
                "type": "string",
                "description": "Knowledge retrieval query.",
            },
            "program_id": {
                "type": ["integer", "null"],
                "description": "Program ID or null for global retrieval.",
            },
            "top_k": {
                "type": "integer",
                "description": "Number of chunks, from 1 to 5.",
            },
        },
    ),
]


PositiveID = Annotated[int, Field(gt=0)]

SearchTerm = Annotated[
    str,
    Field(min_length=1, max_length=200),
]


class ToolArguments(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )


class SearchProgramsArgs(ToolArguments):
    search: SearchTerm | None
    university: SearchTerm | None
    language: SearchTerm | None
    limit: int = Field(ge=1, le=20)


class GetProgramDetailsArgs(ToolArguments):
    program_id: PositiveID


class CompareProgramsArgs(ToolArguments):
    program_ids: list[PositiveID] = Field(
        min_length=2,
        max_length=3,
    )

    @field_validator("program_ids")
    @classmethod
    def validate_unique_ids(cls, values):
        if len(set(values)) != len(values):
            raise ValueError(
                "Program IDs must be unique."
            )

        return values


class RetrieveKnowledgeArgs(ToolArguments):
    question: str = Field(
        min_length=1,
        max_length=2000,
    )
    program_id: PositiveID | None
    top_k: int = Field(ge=1, le=5)


TOOL_ARGUMENT_MODELS = {
    "search_programs": SearchProgramsArgs,
    "get_program_details": GetProgramDetailsArgs,
    "compare_programs": CompareProgramsArgs,
    "retrieve_knowledge": RetrieveKnowledgeArgs,
}


class AgentSource(BaseModel):
    source_id: str
    program_id: int
    university: str
    program_name: str
    title: str
    source_url: HttpUrl
    last_checked: str | None = None

    # These are only available for knowledge chunks.
    chunk_id: str | None = None
    similarity: float | None = None


PROGRAM_QUERY = """
SELECT
    p.id AS program_id,
    u.name AS university,
    u.short_name AS university_short_name,
    p.program_name,
    p.degree,
    p.duration_semesters,
    p.credits,
    p.start_semester,
    p.language,
    p.admission_type,
    p.application_deadline,
    p.source_url,
    p.last_checked
FROM programs AS p
JOIN universities AS u
    ON p.university_id = u.id
"""


class ToolExecutor:
    """Validate and execute read-only StudyMatch tools."""

    def __init__(
        self,
        engine: Engine,
        retriever: Retriever | None = None,
    ):
        self.engine = engine

        self.retriever = (
            retriever
            if retriever is not None
            else Retriever(engine=engine)
        )

        self.source_map: dict[str, AgentSource] = {}

        self.source_keys: dict[tuple[str, str], str] = {}

    def _register_source(
        self,
        key: tuple[str, str],
        **metadata,
    ) -> str:
        """Assign a stable source identifier for this run."""

        if key in self.source_keys:
            return self.source_keys[key]

        source_id = f"S{len(self.source_map) + 1}"

        source = AgentSource(
            source_id=source_id,
            **metadata,
        )

        self.source_map[source_id] = source
        self.source_keys[key] = source_id

        return source_id

    def _program_evidence(
        self,
        row: dict,
    ) -> dict:
        """Convert a program row into citable evidence."""

        result = dict(row)

        source_url = result.pop("source_url")
        last_checked = result["last_checked"]

        source_id = self._register_source(
            (
                "program",
                str(result["program_id"]),
            ),
            program_id=result["program_id"],
            university=result["university"],
            program_name=result["program_name"],
            title="Official program information",
            source_url=source_url,
            last_checked=(
                str(last_checked)
                if last_checked is not None
                else None
            ),
        )

        result["source_id"] = source_id

        return result

    def _query_rows(
        self,
        statement,
        parameters: dict,
    ) -> list[dict]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                statement,
                parameters,
            ).mappings().all()

        return [dict(row) for row in rows]

    def search_programs(
        self,
        args: SearchProgramsArgs,
    ) -> dict:
        """Search programs using structured filters."""

        conditions = []
        parameters = {"limit": args.limit}

        if args.search is not None:
            conditions.append(
                "strpos(lower(p.program_name), "
                "lower(:search)) > 0"
            )

            parameters["search"] = args.search

        if args.university is not None:
            conditions.append(
                "("
                "strpos(lower(u.name), "
                "lower(:university)) > 0 "
                "OR "
                "strpos(lower(u.short_name), "
                "lower(:university)) > 0"
                ")"
            )

            parameters["university"] = args.university

        if args.language is not None:
            conditions.append(
                "strpos("
                "lower(CAST(p.language AS TEXT)), "
                "lower(:language)"
                ") > 0"
            )

            parameters["language"] = args.language

        sql = PROGRAM_QUERY

        if conditions:
            sql += " WHERE " + " AND ".join(conditions)

        sql += " ORDER BY p.program_name, p.id LIMIT :limit"

        rows = self._query_rows(
            text(sql),
            parameters,
        )

        return {
            "ok": True,
            "programs": [
                self._program_evidence(row)
                for row in rows
            ],
        }

    def get_program_details(
        self,
        args: GetProgramDetailsArgs,
    ) -> dict:
        """Retrieve details of one program."""

        rows = self._query_rows(
            text(
                PROGRAM_QUERY
                + " WHERE p.id = :program_id"
            ),
            {"program_id": args.program_id},
        )

        if not rows:
            return {
                "ok": True,
                "program": None,
                "message": "Program not found.",
            }

        return {
            "ok": True,
            "program": self._program_evidence(
                rows[0]
            ),
        }

    def compare_programs(
        self,
        args: CompareProgramsArgs,
    ) -> dict:
        """Compare two or three programs in input order."""

        statement = text(
            PROGRAM_QUERY
            + " WHERE p.id IN :program_ids"
        ).bindparams(
            bindparam(
                "program_ids",
                expanding=True,
            )
        )

        rows = self._query_rows(
            statement,
            {"program_ids": args.program_ids},
        )

        by_id = {
            row["program_id"]: row
            for row in rows
        }

        missing_ids = [
            program_id
            for program_id in args.program_ids
            if program_id not in by_id
        ]

        return {
            "ok": True,
            "programs": [
                self._program_evidence(
                    by_id[program_id]
                )
                for program_id in args.program_ids
                if program_id in by_id
            ],
            "missing_program_ids": missing_ids,
        }

    def retrieve_knowledge(
        self,
        args: RetrieveKnowledgeArgs,
    ) -> dict:
        """Retrieve relevant RAG knowledge chunks."""

        chunks = self.retriever.retrieve(
            args.question,
            top_k=args.top_k,
            program_id=args.program_id,
        )

        results = []

        for chunk in chunks:
            source_id = self._register_source(
                ("chunk", chunk.chunk_id),
                program_id=chunk.program_id,
                university=chunk.university,
                program_name=chunk.program_name,
                title=chunk.title,
                source_url=chunk.source_url,
                last_checked=str(chunk.last_checked),
                chunk_id=chunk.chunk_id,
                similarity=chunk.similarity,
            )

            results.append({
                "source_id": source_id,
                "program_id": chunk.program_id,
                "university": chunk.university,
                "program_name": chunk.program_name,
                "document_type": chunk.document_type,
                "title": chunk.title,
                "text": chunk.text,
            })

        return {
            "ok": True,
            "chunks": results,
        }

    def execute(
        self,
        name: str,
        arguments: str,
    ) -> dict:
        """Validate and dispatch a requested tool."""

        model = TOOL_ARGUMENT_MODELS.get(name)

        if model is None:
            return {
                "ok": False,
                "error": "unknown_tool",
            }

        if len(arguments) > 8000:
            return {
                "ok": False,
                "error": "arguments_too_large",
            }

        try:
            validated_args = model.model_validate_json(
                arguments
            )

        except ValidationError:
            return {
                "ok": False,
                "error": "invalid_tool_arguments",
            }

        handlers = {
            "search_programs": self.search_programs,
            "get_program_details": self.get_program_details,
            "compare_programs": self.compare_programs,
            "retrieve_knowledge": self.retrieve_knowledge,
        }

        return handlers[name](validated_args)
