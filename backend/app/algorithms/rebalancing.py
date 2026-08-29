import json
import math
from typing import List, Dict, Any

def compute_workload_metrics(faculty_list: List[Any]) -> Dict[str, Any]:
    if not faculty_list:
        return {
            "overloaded_faculty_count": 0,
            "underutilized_faculty_count": 0,
            "avg_caseload": 0.0,
            "caseload_std_dev": 0.0,
            "utilization_distribution": [],
            "transferred_students_count": 0
        }

    caseloads = [f["current_caseload"] if isinstance(f, dict) else f.current_caseload for f in faculty_list]
    max_caseloads = [f["max_caseload"] if isinstance(f, dict) else f.max_caseload for f in faculty_list]
    
    overloaded_count = 0
    underutilized_count = 0
    utilization_dist = []

    for idx, f in enumerate(faculty_list):
        f_id = f["id"] if isinstance(f, dict) else f.id
        f_name = f["name"] if isinstance(f, dict) else f.name
        cur = f["current_caseload"] if isinstance(f, dict) else f.current_caseload
        mx = f["max_caseload"] if isinstance(f, dict) else f.max_caseload
        ratio = cur / mx if mx > 0 else 1.0

        if ratio > 0.85:
            overloaded_count += 1
        elif ratio < 0.65:
            underutilized_count += 1

        utilization_dist.append({
            "faculty_id": f_id,
            "faculty_name": f_name,
            "current_caseload": cur,
            "max_caseload": mx,
            "capacity_ratio": round(ratio * 100, 1)
        })

    avg_case = sum(caseloads) / len(caseloads)
    variance = sum((c - avg_case) ** 2 for c in caseloads) / len(caseloads)
    std_dev = math.sqrt(variance)

    return {
        "overloaded_faculty_count": overloaded_count,
        "underutilized_faculty_count": underutilized_count,
        "avg_caseload": round(avg_case, 1),
        "caseload_std_dev": round(std_dev, 2),
        "utilization_distribution": utilization_dist,
        "transferred_students_count": 0
    }

def simulate_workload_rebalancing(
    faculty_list: List[Any],
    student_list: List[Any],
    overload_threshold: float = 0.85
) -> Dict[str, Any]:
    # Snapshot BEFORE metrics
    before_metrics = compute_workload_metrics(faculty_list)

    # Deep copy faculty state for simulation
    sim_faculty = []
    for f in faculty_list:
        sim_faculty.append({
            "id": f.id,
            "name": f.name,
            "department": f.department,
            "expertise_subjects": json.loads(f.expertise_subjects) if isinstance(f.expertise_subjects, str) else f.expertise_subjects,
            "languages": json.loads(f.languages) if isinstance(f.languages, str) else f.languages,
            "max_caseload": f.max_caseload,
            "current_caseload": f.current_caseload,
            "rating": f.rating,
            "avg_response_time_hrs": f.avg_response_time_hrs,
        })

    # Map students by assigned faculty
    overloaded_faculty_ids = [
        f["id"] for f in sim_faculty if (f["current_caseload"] / f["max_caseload"]) > overload_threshold
    ]

    proposed_reassignments = []
    
    # Process reassignments
    for f_over in sim_faculty:
        if f_over["id"] not in overloaded_faculty_ids:
            continue

        target_excess = f_over["current_caseload"] - int(f_over["max_caseload"] * 0.75)
        if target_excess <= 0:
            continue

        # Find eligible students assigned to this overloaded faculty
        eligible_students = [
            s for s in student_list if s.assigned_faculty_id == f_over["id"]
        ]

        # Prioritize low/medium risk students for reassignment first (keep critical students with primary advisor if possible)
        eligible_students.sort(key=lambda s: 0 if s.risk_level in ["Low", "Medium"] else 1)

        transferred_for_fac = 0
        for st in eligible_students:
            if transferred_for_fac >= target_excess:
                break

            # Find best receiving faculty with available capacity (<70% capacity)
            best_receiver = None
            best_score = -1.0

            st_weak = json.loads(st.weak_subjects) if isinstance(st.weak_subjects, str) else st.weak_subjects

            for f_rec in sim_faculty:
                if f_rec["id"] == f_over["id"]:
                    continue

                rec_ratio = f_rec["current_caseload"] / f_rec["max_caseload"]
                if rec_ratio >= 0.75:
                    continue  # Do not overload receiving faculty

                # Score receiver suitability
                matched_sub = len([sub for sub in st_weak if sub in f_rec["expertise_subjects"]])
                lang_match = 1 if st.preferred_language in f_rec["languages"] else 0
                cap_availability = 1.0 - rec_ratio

                score = (matched_sub * 3.0) + (lang_match * 2.0) + (cap_availability * 5.0)

                if score > best_score:
                    best_score = score
                    best_receiver = f_rec

            if best_receiver:
                # Perform simulated transfer
                f_over["current_caseload"] -= 1
                best_receiver["current_caseload"] += 1
                transferred_for_fac += 1

                reason = (
                    f"Reassigned from overloaded advisor {f_over['name']} "
                    f"({round(f_over['current_caseload']/f_over['max_caseload']*100)}% cap) to "
                    f"{best_receiver['name']} with available capacity."
                )

                proposed_reassignments.append({
                    "student_id": st.id,
                    "student_name": st.name,
                    "from_faculty_id": f_over["id"],
                    "from_faculty_name": f_over["name"],
                    "to_faculty_id": best_receiver["id"],
                    "to_faculty_name": best_receiver["name"],
                    "reason": reason
                })

    # Snapshot AFTER metrics
    after_metrics = compute_workload_metrics(sim_faculty)
    after_metrics["transferred_students_count"] = len(proposed_reassignments)

    return {
        "before_metrics": before_metrics,
        "after_metrics": after_metrics,
        "proposed_reassignments": proposed_reassignments
    }
