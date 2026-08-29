import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import Faculty, Student
from backend.app.algorithms.rebalancing import compute_workload_metrics

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    faculty_list = db.query(Faculty).all()
    student_list = db.query(Student).all()

    total_students = len(student_list)
    total_faculty = len(faculty_list)

    # Workload stats
    overloaded_advisors = sum(1 for f in faculty_list if (f.current_caseload / f.max_caseload) > 0.85)
    
    # Onboarding stats
    completed_onboarding = sum(1 for f in faculty_list if f.onboarding_status == "Completed")
    onboarding_completion_pct = round((completed_onboarding / total_faculty) * 100, 1) if total_faculty > 0 else 0.0

    # At-Risk students
    at_risk_students = sum(1 for s in student_list if s.risk_level in ["High", "Critical"])

    # High response time faculty
    delayed_faculty = [f for f in faculty_list if f.avg_response_time_hrs > 18.0]

    # AI Priority Recommendation Logic
    if overloaded_advisors > 0:
        priority_issue = f"{overloaded_advisors} Faculty Members Exceeding 85% Caseload Capacity"
        priority_root_cause = "Uneven student distribution across Tier 2/3 city intake batches resulting in advisor bottleneck."
        priority_action = f"Run Workload Rebalancing Simulation to redistribute students across {total_faculty - overloaded_advisors} faculty with spare capacity."
        priority_level = "Critical"
    elif at_risk_students > 5:
        priority_issue = f"{at_risk_students} Students Flagged at High/Critical Academic Risk"
        priority_root_cause = "Insufficient 1-on-1 advisor sessions recorded in foundational subjects (Python & Calculus)."
        priority_action = "Execute AI Student-Faculty Matching engine to assign specialized lead advisors to critical risk students."
        priority_level = "High"
    else:
        priority_issue = "All Academic Operations & Caseloads Operating Within Target Benchmarks"
        priority_root_cause = "Faculty workloads and student engagement metrics are balanced."
        priority_action = "Continue routine monitoring and onboarding completion for newly joined faculty."
        priority_level = "Normal"

    return {
        "total_students": total_students,
        "total_faculty": total_faculty,
        "overloaded_advisors": overloaded_advisors,
        "onboarding_completion_pct": onboarding_completion_pct,
        "at_risk_students": at_risk_students,
        "ai_priority": {
            "issue": priority_issue,
            "root_cause": priority_root_cause,
            "recommended_action": priority_action,
            "level": priority_level
        }
    }
