from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import Faculty, Student, Reassignment, Intervention
from backend.app.seed import seed_database

router = APIRouter(prefix="/api/demo", tags=["Demo Management"])

@router.post("/reset")
def reset_demo_database():
    """
    DEMO ONLY: Safely resets database tables, reassignments, and interventions
    back to the original clean 12-faculty / 50-student synthetic state.
    """
    seed_database()

    db: Session = next(get_db())
    try:
        fac_count = db.query(Faculty).count()
        stu_count = db.query(Student).count()
        overloaded_count = sum(1 for f in db.query(Faculty).all() if (f.current_caseload / f.max_caseload) > 0.85)
        reassign_count = db.query(Reassignment).count()
        intervention_count = db.query(Intervention).count()

        return {
            "status": "success",
            "message": "EduSync AI database successfully reset to clean synthetic demo state.",
            "demo_stats": {
                "faculty_count": fac_count,
                "student_count": stu_count,
                "overloaded_faculty_count": overloaded_count,
                "reassignments_count": reassign_count,
                "interventions_count": intervention_count,
                "demo_student_id": 1,
                "demo_student_name": "Rahul Verma"
            }
        }
    finally:
        db.close()
