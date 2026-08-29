import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import Student, Faculty
from backend.app.schemas import StudentSchema

router = APIRouter(prefix="/api/students", tags=["Students"])

@router.get("", response_model=list[StudentSchema])
def get_students(db: Session = Depends(get_db)):
    students = db.query(Student).all()
    result = []
    
    # Map faculty names
    faculty_map = {f.id: f.name for f in db.query(Faculty).all()}

    for s in students:
        weak_list = json.loads(s.weak_subjects) if isinstance(s.weak_subjects, str) else s.weak_subjects
        result.append(StudentSchema(
            id=s.id,
            name=s.name,
            email=s.email,
            year=s.year,
            major=s.major,
            weak_subjects=weak_list,
            preferred_language=s.preferred_language,
            risk_level=s.risk_level,
            assigned_faculty_id=s.assigned_faculty_id,
            assigned_faculty_name=faculty_map.get(s.assigned_faculty_id, "Unassigned"),
            engagement_score=s.engagement_score
        ))
    return result

@router.get("/{student_id}", response_model=StudentSchema)
def get_student_by_id(student_id: int, db: Session = Depends(get_db)):
    s = db.query(Student).filter(Student.id == student_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")

    faculty_map = {f.id: f.name for f in db.query(Faculty).all()}
    weak_list = json.loads(s.weak_subjects) if isinstance(s.weak_subjects, str) else s.weak_subjects

    return StudentSchema(
        id=s.id,
        name=s.name,
        email=s.email,
        year=s.year,
        major=s.major,
        weak_subjects=weak_list,
        preferred_language=s.preferred_language,
        risk_level=s.risk_level,
        assigned_faculty_id=s.assigned_faculty_id,
        assigned_faculty_name=faculty_map.get(s.assigned_faculty_id, "Unassigned"),
        engagement_score=s.engagement_score
    )
