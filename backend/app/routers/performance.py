import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import Faculty, Intervention
from backend.app.schemas import PerformanceRiskItem, InterveneRequest
from backend.app.algorithms.performance_risk import calculate_advisor_performance_risk

router = APIRouter(prefix="/api/performance", tags=["Performance"])

@router.get("/risks", response_model=list[PerformanceRiskItem])
def get_performance_risks(db: Session = Depends(get_db)):
    faculty_list = db.query(Faculty).all()
    results = []

    for f in faculty_list:
        risk_data = calculate_advisor_performance_risk(f)
        results.append(PerformanceRiskItem(**risk_data))

    # Sort descending by risk score
    results.sort(key=lambda x: x.risk_score, reverse=True)
    return results

@router.post("/intervene")
def trigger_intervention(req: InterveneRequest, db: Session = Depends(get_db)):
    fac = db.query(Faculty).filter(Faculty.id == req.faculty_id).first()
    if not fac:
        raise HTTPException(status_code=404, detail="Faculty member not found")

    risk_data = calculate_advisor_performance_risk(fac)

    intervention = Intervention(
        faculty_id=fac.id,
        risk_score=risk_data["risk_score"],
        risk_factors=json.dumps(risk_data["contributing_factors"]),
        recommended_action=f"{req.intervention_type}: {risk_data['recommended_intervention']}",
        status="Applied"
    )
    db.add(intervention)
    db.commit()

    return {
        "status": "success",
        "message": f"Successfully triggered intervention for {fac.name}.",
        "intervention": {
            "faculty_id": fac.id,
            "faculty_name": fac.name,
            "intervention_type": req.intervention_type,
            "action": risk_data["recommended_intervention"]
        }
    }
