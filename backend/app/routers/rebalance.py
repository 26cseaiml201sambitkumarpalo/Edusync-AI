import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import Faculty, Student, Reassignment
from backend.app.schemas import (
    RebalanceSimulateRequest,
    RebalanceSimulateResponse,
    RebalanceApplyRequest
)
from backend.app.algorithms.rebalancing import (
    compute_workload_metrics,
    simulate_workload_rebalancing
)

router = APIRouter(prefix="/api/rebalance", tags=["Rebalance"])

@router.get("/detect")
def detect_workload_imbalance(db: Session = Depends(get_db)):
    faculty_members = db.query(Faculty).all()
    metrics = compute_workload_metrics(faculty_members)

    overloaded_faculty = []
    receiving_faculty = []

    for f in faculty_members:
        exp_list = json.loads(f.expertise_subjects) if isinstance(f.expertise_subjects, str) else f.expertise_subjects
        lang_list = json.loads(f.languages) if isinstance(f.languages, str) else f.languages
        ratio = (f.current_caseload / f.max_caseload) if f.max_caseload > 0 else 1.0

        item = {
            "id": f.id,
            "name": f.name,
            "department": f.department,
            "current_caseload": f.current_caseload,
            "max_caseload": f.max_caseload,
            "capacity_ratio": round(ratio * 100, 1),
            "expertise_subjects": exp_list,
            "languages": lang_list
        }

        if ratio > 0.85:
            overloaded_faculty.append(item)
        elif ratio < 0.70:
            receiving_faculty.append(item)

    return {
        "metrics": metrics,
        "overloaded_faculty": overloaded_faculty,
        "receiving_faculty": receiving_faculty
    }

@router.post("/simulate", response_model=RebalanceSimulateResponse)
def simulate_rebalancing(req: RebalanceSimulateRequest, db: Session = Depends(get_db)):
    faculty_list = db.query(Faculty).all()
    student_list = db.query(Student).all()

    sim_result = simulate_workload_rebalancing(faculty_list, student_list, req.overload_threshold)

    return sim_result

@router.post("/apply")
def apply_rebalancing(req: RebalanceApplyRequest, db: Session = Depends(get_db)):
    applied_count = 0

    for item in req.reassignments:
        student = db.query(Student).filter(Student.id == item.student_id).first()
        from_fac = db.query(Faculty).filter(Faculty.id == item.from_faculty_id).first()
        to_fac = db.query(Faculty).filter(Faculty.id == item.to_faculty_id).first()

        if student and from_fac and to_fac:
            # Update student assignment
            student.assigned_faculty_id = to_fac.id
            
            # Adjust caseloads
            if from_fac.current_caseload > 0:
                from_fac.current_caseload -= 1
            to_fac.current_caseload += 1

            # Log reassignment
            reassign_log = Reassignment(
                student_id=student.id,
                from_faculty_id=from_fac.id,
                to_faculty_id=to_fac.id,
                reason=item.reason
            )
            db.add(reassign_log)
            applied_count += 1

    db.commit()

    return {
        "status": "success",
        "message": f"Successfully applied workload rebalancing for {applied_count} students.",
        "applied_count": applied_count
    }
