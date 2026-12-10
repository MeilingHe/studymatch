import os

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


# Configure the test environment before importing application modules.
os.environ["APP_ENV"] = "testing"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"


from studymatch.db.database import Base, get_db
from studymatch.db.models import ProgramModel, UniversityModel
from studymatch.main import app


TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={
        "check_same_thread": False
    },
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    yield


@pytest.fixture
def sample_data():
    db = TestingSessionLocal()

    tu_berlin = UniversityModel(
        name="Technische Universität Berlin",
        short_name="TU Berlin",
    )

    tum = UniversityModel(
        name="Technische Universität München",
        short_name="TUM",
    )

    db.add_all([
        tu_berlin,
        tum,
    ])

    db.flush()

    programs = [
        ProgramModel(
            university_id=tu_berlin.id,
            program_name="Computer Science (Informatik)",
            degree="Master of Science",
            duration_semesters=4,
            credits=120,
            start_semester="Sommer- und Wintersemester",
            language="English",
            admission_type="zulassungsfrei",
            source_url=(
                "https://www.tu.berlin/studieren/studienangebot/"
                "gesamtes-studienangebot/studiengang/"
                "computer-science-informatik-m-sc"
            ),
        ),
        ProgramModel(
            university_id=tum.id,
            program_name="Informatik",
            degree="Master of Science",
            duration_semesters=4,
            credits=120,
            start_semester="Sommer- und Wintersemester",
            language="English",
            admission_type="Eignungsverfahren für Masterstudiengänge",
            application_deadline=(
                "Wintersemester: 01.02. – 31.05. "
                "Sommersemester: 01.10. – 30.11."
            ),
            source_url=(
                "https://www.tum.de/studium/studienangebot/detail/"
                "informatik-master-of-science-msc"
            ),
        ),
    ]

    db.add_all(programs)
    db.commit()
    db.close()


@pytest.fixture
def test_session_factory():
    return TestingSessionLocal