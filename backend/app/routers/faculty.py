import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import Faculty
from backend.app.schemas import FacultySchema

router = APIRouter(prefix="/api/faculty", tags=["Faculty"])

@router.get("", response_model=list[FacultySchema])
def get_faculty(db: Session = Depends(get_db)):
    faculty_members = db.query(Faculty).all()
    result = []

    for f in faculty_members:
        exp_list = json.loads(f.expertise_subjects) if isinstance(f.expertise_subjects, str) else f.expertise_subjects
        lang_list = json.loads(f.languages) if isinstance(f.languages, str) else f.languages
        ratio = round((f.current_caseload / f.max_caseload) * 100, 1) if f.max_caseload > 0 else 100.0

        result.append(FacultySchema(
            id=f.id,
            name=f.name,
            email=f.email,
            department=f.department,
            expertise_subjects=exp_list,
            languages=lang_list,
            max_caseload=f.max_caseload,
            current_caseload=f.current_caseload,
            capacity_ratio=ratio,
            is_overloaded=ratio > 85.0,
            rating=f.rating,
            avg_response_time_hrs=f.avg_response_time_hrs,
            onboarding_status=f.onboarding_status
        ))
    return result
