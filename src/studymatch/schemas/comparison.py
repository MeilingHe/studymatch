from pydantic import BaseModel

from studymatch.schemas.program import ProgramResponse

class ProgramComparisonResponse(BaseModel):
    programs: list[ProgramResponse]