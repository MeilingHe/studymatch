from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from studymatch.db.database import get_db
from studymatch.db.models import UniversityModel, ProgramModel
from studymatch.schemas.university import UniversityResponse

router = APIRouter(
    prefix="/universities",
    tags=["universities"],
)

@router.get("", response_model=list[UniversityResponse])
def get_universities(db: Session = Depends(get_db)):
    universities = db.scalars(select(UniversityModel)).all()
    return universities

@router.get("/{university_id}", response_model=UniversityResponse)
def get_university(university_id: int, db: Session = Depends(get_db)):
    university = db.get(UniversityModel, university_id)

    if university is None:
        raise HTTPException(
            status_code=404,
            detail="University not found",
        )
    return university

