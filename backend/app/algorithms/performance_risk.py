from typing import List, Dict, Any

def calculate_advisor_performance_risk(faculty: Any) -> Dict[str, Any]:
    current_case = faculty.current_caseload
    max_case = faculty.max_caseload
    caseload_ratio = current_case / max_case if max_case > 0 else 1.0
    resp_time = faculty.avg_response_time_hrs
    rating = faculty.rating
    onboarding = faculty.onboarding_status

    contributing_factors = []

    # 1. Response Time Factor (35%)
    resp_score = min(100.0, (resp_time / 24.0) * 100.0)
    if resp_time > 18.0:
        contributing_factors.append(f"High query response delay ({resp_time} hrs avg vs <12 hrs benchmark)")

    # 2. Caseload Utilization Factor (35%)
    case_score = min(100.0, caseload_ratio * 100.0)
    if caseload_ratio > 0.85:
        contributing_factors.append(f"Caseload overload ({current_case}/{max_case} capacity, {round(caseload_ratio*100)}%)")

    # 3. Student Rating Factor (20%)
    rating_score = max(0.0, (5.0 - rating) * 20.0)
    if rating < 4.0:
        contributing_factors.append(f"Below average student satisfaction rating ({rating}/5.0)")

    # 4. Onboarding Status Factor (10%)
    if onboarding == "Pending":
        onboarding_score = 100.0
        contributing_factors.append("Onboarding orientation pending")
    elif onboarding == "In Progress":
        onboarding_score = 50.0
        contributing_factors.append("Onboarding orientation in progress")
    else:
        onboarding_score = 0.0

    # Total Risk Score (0 - 100)
    risk_score = round(
        (0.35 * resp_score) +
        (0.35 * case_score) +
        (0.20 * rating_score) +
        (0.10 * onboarding_score),
        1
    )

    # Classify Risk Level
    if risk_score >= 70.0:
        risk_level = "Critical"
    elif risk_score >= 50.0:
        risk_level = "High"
    elif risk_score >= 30.0:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # Recommend Intervention
    if "Caseload overload" in str(contributing_factors) and resp_time > 15.0:
        recommended_intervention = "Trigger Workload Rebalancing & pause new student assignments."
    elif onboarding in ["Pending", "In Progress"]:
        recommended_intervention = "Assign AI Copilot onboarding refresher modules & peer mentor."
    elif rating < 4.0:
        recommended_intervention = "Schedule advising quality review & student feedback assessment."
    else:
        recommended_intervention = "Routine monitoring — workload and service standards optimal."

    if not contributing_factors:
        contributing_factors.append("All performance and capacity indicators within safe operating parameters")

    return {
        "faculty_id": faculty.id,
        "faculty_name": faculty.name,
        "department": faculty.department,
        "current_caseload": current_case,
        "max_caseload": max_case,
        "avg_response_time_hrs": resp_time,
        "rating": rating,
        "onboarding_status": onboarding,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "contributing_factors": contributing_factors,
        "recommended_intervention": recommended_intervention
    }
