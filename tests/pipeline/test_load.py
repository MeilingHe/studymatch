from datetime import datetime, timezone

from sqlalchemy import select

import studymatch.pipeline.load as load_module
from studymatch.db.models import ProgramModel, UniversityModel
from studymatch.models import Program


def make_program(
    source_url: str,
    program_name: str = "Informatik",
    university: str = "Technische Universität München",
    university_short_name: str = "TUM",
    credits: int = 120,
    language: str = "English",
) -> Program:
    return Program(
        university=university,
        university_short_name=university_short_name,
        program_name=program_name,
        degree="Master of Science",
        duration_semesters=4,
        credits=credits,
        start_semester="Sommer- und Wintersemester",
        language=language,
        admission_type="Eignungsverfahren für Masterstudiengänge",
        application_deadline=(
            "Wintersemester: 01.02. – 31.05. "
            "Sommersemester: 01.10. – 30.11."
        ),
        source_url=source_url,
        last_checked=datetime.now(timezone.utc),
    )


def test_save_program_creates_university_and_program(
    monkeypatch,
    test_session_factory,
):
    monkeypatch.setattr(
        load_module,
        "SessionLocal",
        test_session_factory,
    )

    program = make_program(
        source_url="https://example.com/tum/informatik"
    )

    load_module.save_program(program)

    with test_session_factory() as db:
        university = db.scalar(
            select(UniversityModel).where(
                UniversityModel.short_name == "TUM"
            )
        )

        saved_program = db.scalar(
            select(ProgramModel).where(
                ProgramModel.source_url
                == "https://example.com/tum/informatik"
            )
        )

        assert university is not None
        assert university.name == "Technische Universität München"

        assert saved_program is not None
        assert saved_program.program_name == "Informatik"
        assert saved_program.degree == "Master of Science"
        assert saved_program.credits == 120
        assert saved_program.language == "English"
        assert saved_program.university_id == university.id


def test_save_program_reuses_existing_university(
    monkeypatch,
    test_session_factory,
):
    monkeypatch.setattr(
        load_module,
        "SessionLocal",
        test_session_factory,
    )

    first_program = make_program(
        source_url="https://example.com/tum/informatik"
    )

    second_program = make_program(
        source_url="https://example.com/tum/data-science",
        program_name="Data Science",
    )

    load_module.save_program(first_program)
    load_module.save_program(second_program)

    with test_session_factory() as db:
        universities = db.scalars(
            select(UniversityModel).where(
                UniversityModel.short_name == "TUM"
            )
        ).all()

        programs = db.scalars(
            select(ProgramModel)
        ).all()

        assert len(universities) == 1
        assert len(programs) == 2


def test_save_program_updates_existing_program(
    monkeypatch,
    test_session_factory,
):
    monkeypatch.setattr(
        load_module,
        "SessionLocal",
        test_session_factory,
    )

    source_url = "https://example.com/tum/informatik"

    original_program = make_program(
        source_url=source_url,
        credits=120,
        language="English",
    )

    load_module.save_program(original_program)

    updated_program = make_program(
        source_url=source_url,
        program_name="Informatik Updated",
        credits=90,
        language="German",
    )

    load_module.save_program(updated_program)

    with test_session_factory() as db:
        programs = db.scalars(
            select(ProgramModel).where(
                ProgramModel.source_url == source_url
            )
        ).all()

        assert len(programs) == 1

        saved_program = programs[0]

        assert saved_program.program_name == "Informatik Updated"
        assert saved_program.credits == 90
        assert saved_program.language == "German"
        assert saved_program.last_checked is not None