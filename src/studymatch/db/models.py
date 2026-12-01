from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from studymatch.db.database import Base

from datetime import datetime
from sqlalchemy import DateTime

class UniversityModel(Base):
    __tablename__ = "universities"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    short_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

class ProgramModel(Base):
    __tablename__ = "programs"

    id: Mapped[int] = mapped_column(primary_key=True)

    university_id: Mapped[int] = mapped_column(
        ForeignKey("universities.id"),
        nullable=False,
    )

    program_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    degree: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    duration_semesters: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    credits: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    start_semester: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    language: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    admission_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    application_deadline: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    source_url: Mapped[str] = mapped_column(
        String(1000),
        unique=True,
        nullable=False,
    )

    last_checked: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    university: Mapped["UniversityModel"] = relationship()

