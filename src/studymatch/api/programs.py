from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Annotated, Literal
from sqlalchemy import select
from sqlalchemy.orm import Session

from studymatch.db.database import get_db
from studymatch.db.models import ProgramModel, UniversityModel
from studymatch.schemas.comparison import ProgramComparisonResponse
from studymatch.schemas.program import ProgramResponse

router = APIRouter(
    prefix="/programs",
    tags=["programs"],
)

@router.get(
    "/compare",
    response_model=ProgramComparisonResponse,
    summary="Compare study programs",
)
def compare_programs(
        ids: Annotated[
            list[int],
            Query(
                min_length=2,
                max_length=5,
            ),
        ],
        db: Session = Depends(get_db),
):
    unique_ids = list(dict.fromkeys(ids))

    if len(unique_ids) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least two different programs are required for comparison",
        )

    if len(unique_ids) > 4:
        raise HTTPException(
           status_code=400,
            detail="A maximum of four programs can be compared",
        )

    statement = select(ProgramModel).where(
        ProgramModel.id.in_(unique_ids)
    )

    programs = db.scalars(statement).all()

    found_ids = {
        program.id
        for program in programs
    }

    missing_ids = [
        program_id
        for program_id in unique_ids
        if program_id not in found_ids
    ]

    if missing_ids:
        raise HTTPException(
            status_code=404,
            detail=f"Programs not found: {missing_ids}",
        )

    program_map = {
        program.id: program
        for program in programs
    }

    ordered_programs = [
        program_map[program_id]
        for program_id in unique_ids
    ]

    return ProgramComparisonResponse(
        programs=ordered_programs
    )

@router.get(
    "",
    response_model=list[ProgramResponse],
    summary="List study programs",
    description="Search and filter university study programs.",
)
def get_programs(
    search: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=100,
            description="Search by program name",
        ),
    ] = None,
    university: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=100,
            description="Filter by university short name, e.g. TUM"
        ),
    ] = None,
    degree: str | None = None,
    language: str | None = None,
    credits: Annotated[
        int | None,
        Query(gt=0),
    ] = None,
    start_semester: str | None = None,
    admission_type: str | None = None,
    sort_order: Literal["asc", "desc"] = "asc",
    limit: Annotated[
        int,
        Query(
            ge=1,
            le=100,
        ),
    ] = 20,
    offset: Annotated[
        int,
        Query(
            ge=0,
        ),
    ] = 0,
    db: Session = Depends(get_db),
):
    statement = select(ProgramModel)

    if search is not None:
        statement = statement.where(
            ProgramModel.program_name.ilike(
                f"%{search}%"
            )
        )

    if university is not None:
        statement = statement.join(UniversityModel).where(
            UniversityModel.short_name == university
        )

    if degree is not None:
        statement = statement.where(
            ProgramModel.degree == degree
        )

    if language is not None:
        statement = statement.where(
            ProgramModel.language.ilike(f"%{language}%")
        )

    if credits is not None:
        statement = statement.where(
            ProgramModel.credits == credits
        )

    if start_semester is not None:
        statement = statement.where(
            ProgramModel.start_semester == start_semester
        )

    if admission_type is not None:
        statement = statement.where(
            ProgramModel.admission_type == admission_type
        )

    if sort_order == "desc":
        statement = statement.order_by(
            ProgramModel.program_name.desc()
        )
    else:
        statement = statement.order_by(
            ProgramModel.program_name.asc()
        )

    statement = (
        statement
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()

@router.get("/{program_id}", response_model=ProgramResponse)
def get_program(program_id: int, db: Session = Depends(get_db)):
    program = db.get(ProgramModel, program_id)

    if program is None:
        raise HTTPException(
            status_code=404,
            detail="Program not found",)

    return program