from datetime import datetime

from pydantic import BaseModel, ConfigDict

class ProgramResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    university_id: int
    program_name: str
    degree: str
    duration_semesters: int | None
    credits: int | None
    start_semester: str | None
    language: str | None
    admission_type: str | None
    application_deadline: str | None
    source_url: str
    last_checked: datetime | None
