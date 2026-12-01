from datetime import datetime

from pydantic import BaseModel


class Program(BaseModel):
    university: str
    university_short_name: str
    program_name: str
    degree: str

    duration_semesters: int | None = None
    credits: int | None = None

    start_semester: str | None = None
    language: str | None = None

    admission_type: str | None = None
    application_deadline: str | None = None

    source_url: str
    last_checked: datetime | None = None
