import json
from typing import List, Dict, Any

def calculate_student_faculty_match(student: Any, faculty_list: List[Any], top_k: int = 3) -> List[Dict[str, Any]]:
    student_weak = json.loads(student.weak_subjects) if isinstance(student.weak_subjects, str) else student.weak_subjects
    student_lang = student.preferred_language
    student_risk = student.risk_level

    results = []

    for fac in faculty_list:
        fac_expertise = json.loads(fac.expertise_subjects) if isinstance(fac.expertise_subjects, str) else fac.expertise_subjects
        fac_languages = json.loads(fac.languages) if isinstance(fac.languages, str) else fac.languages

        # 1. Subject Compatibility Score (40%)
        matched_subjects = [s for s in student_weak if s in fac_expertise]
        if len(student_weak) > 0:
            subject_match_ratio = len(matched_subjects) / len(student_weak)
            subject_score = round(subject_match_ratio * 100.0, 1)
        else:
            subject_score = 100.0

        # 2. Language Compatibility Score (20%)
        if student_lang in fac_languages:
            language_score = 100.0
        elif "English" in fac_languages:
            language_score = 60.0
        else:
            language_score = 25.0

        # 3. Capacity Availability Score (20%)
        capacity_ratio = fac.current_caseload / fac.max_caseload if fac.max_caseload > 0 else 1.0
        if capacity_ratio >= 1.0:
            capacity_score = 0.0
        else:
            capacity_score = round((1.0 - capacity_ratio) * 100.0, 1)

        # 4. Risk / Service Quality Alignment Score (20%)
        # For High/Critical risk students, favor faculty with high rating (>4.5) and low response time (<10 hrs)
        rating_norm = (fac.rating / 5.0) * 100.0
        response_norm = max(0.0, (1.0 - (fac.avg_response_time_hrs / 30.0))) * 100.0
        
        if student_risk in ["High", "Critical"]:
            quality_score = round((0.6 * rating_norm) + (0.4 * response_norm), 1)
        else:
            quality_score = round((0.5 * rating_norm) + (0.5 * capacity_score), 1)

        # Weighted Total Score
        total_score = round(
            (0.40 * subject_score) +
            (0.20 * language_score) +
            (0.20 * capacity_score) +
            (0.20 * quality_score),
            1
        )

        # Hard penalty if at or above capacity (unless zero choice)
        if capacity_ratio >= 1.0:
            total_score = max(0.0, total_score - 100.0)

        # Generate Deterministic Explanation String
        available_cap_pct = round((1.0 - capacity_ratio) * 100) if capacity_ratio < 1.0 else 0
        
        exp_parts = []
        if len(matched_subjects) > 0:
            exp_parts.append(f"matches {len(matched_subjects)}/{len(student_weak)} weak subjects ({', '.join(matched_subjects)})")
        else:
            exp_parts.append("provides broad academic mentorship")

        if student_lang in fac_languages:
            exp_parts.append(f"speaks student's preferred language ({student_lang})")

        if available_cap_pct > 0:
            exp_parts.append(f"has {available_cap_pct}% available capacity ({fac.max_caseload - fac.current_caseload} slots)")
        else:
            exp_parts.append("currently at maximum caseload capacity")

        if fac.rating >= 4.5:
            exp_parts.append(f"maintains a high service rating ({fac.rating}/5.0)")

        explanation = f"Recommended because {fac.name} " + ", ".join(exp_parts) + "."

        results.append({
            "faculty_id": fac.id,
            "faculty_name": fac.name,
            "department": fac.department,
            "total_score": total_score,
            "matched_subjects": matched_subjects,
            "languages": fac_languages,
            "current_caseload": fac.current_caseload,
            "max_caseload": fac.max_caseload,
            "breakdown": {
                "subject_match_score": subject_score,
                "language_match_score": language_score,
                "capacity_score": capacity_score,
                "risk_alignment_score": quality_score
            },
            "explanation": explanation
        })

    # Sort descending by total match score
    results.sort(key=lambda x: x["total_score"], reverse=True)
    return results[:top_k]
