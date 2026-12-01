from datetime import datetime, timezone
from sqlalchemy import select

from studymatch.db.database import SessionLocal
from studymatch.db.models import ProgramModel, UniversityModel
from studymatch.models import Program


def save_program(program: Program) -> None:
    checked_at = datetime.now(timezone.utc)

    with SessionLocal() as session:
        university = session.scalar(
            select(UniversityModel).where(
                UniversityModel.short_name
                == program.university_short_name
            )
        )

        if university is None:
            university = UniversityModel(
                name=program.university,
                short_name=program.university_short_name,
            )

            session.add(university)
            session.flush()

        existing_program = session.scalar(
            select(ProgramModel).where(
                ProgramModel.source_url == program.source_url
            )
        )

        if existing_program is None:
            db_program = ProgramModel(
                university_id=university.id,
                program_name=program.program_name,
                degree=program.degree,
                duration_semesters=program.duration_semesters,
                credits=program.credits,
                start_semester=program.start_semester,
                language=program.language,
                admission_type=program.admission_type,
                application_deadline=program.application_deadline,
                source_url=program.source_url,
                last_checked=program.last_checked,
            )

            session.add(db_program)

        else:
            existing_program.university_id = university.id
            existing_program.program_name = program.program_name
            existing_program.degree = program.degree
            existing_program.duration_semesters = (
                program.duration_semesters
            )
            existing_program.credits = program.credits
            existing_program.start_semester = program.start_semester
            existing_program.language = program.language
            existing_program.admission_type = (
                program.admission_type
            )
            existing_program.application_deadline = (
                program.application_deadline
            )
            existing_program.last_checked = checked_at

        session.commit()