import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import Student, Faculty
from backend.app.schemas import MatchRequest, MatchResponse, StudentSchema
from backend.app.algorithms.matching import calculate_student_faculty_match

router = APIRouter(prefix="/api/matching", tags=["Matching"])

@router.post("/recommend", response_model=MatchResponse)
def get_student_faculty_recommendations(req: MatchRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == req.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    faculty_list = db.query(Faculty).all()
    faculty_map = {f.id: f.name for f in faculty_list}

    recommendations = calculate_student_faculty_match(student, faculty_list, top_k=req.top_k)

    weak_list = json.loads(student.weak_subjects) if isinstance(student.weak_subjects, str) else student.weak_subjects

    student_schema = StudentSchema(
        id=student.id,
        name=student.name,
        email=student.email,
        year=student.year,
        major=student.major,
        weak_subjects=weak_list,
        preferred_language=student.preferred_language,
        risk_level=student.risk_level,
        assigned_faculty_id=student.assigned_faculty_id,
        assigned_faculty_name=faculty_map.get(student.assigned_faculty_id, "Unassigned"),
        engagement_score=student.engagement_score
    )

    return MatchResponse(
        student=student_schema,
        recommendations=recommendations
    )
