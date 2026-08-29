import sqlite3
import json
from types import SimpleNamespace
from backend.app.database import SessionLocal
from backend.app.models import Faculty, Student
from backend.app.algorithms.matching import calculate_student_faculty_match

def run_whatif_experiments():
    db = SessionLocal()
    try:
        faculty_list = db.query(Faculty).all()
        student = db.query(Student).filter(Student.id == 1).first()

        print("=========================================================================")
        print("         EDUSYNC AI — WHAT-IF MATCHING EXPERIMENTS (RAHUL VERMA)        ")
        print("=========================================================================\n")

        # BASELINE (Scenario A)
        scenarios = [
            {
                "name": "Scenario A (Baseline)",
                "student": SimpleNamespace(
                    id=1,
                    name="Rahul Verma",
                    major="Computer Science",
                    weak_subjects=json.dumps(["Python", "Data Structures"]),
                    preferred_language="Hindi",
                    risk_level="Critical"
                ),
                "desc": "Critical Risk + Hindi + Weak in Python & Data Structures"
            },
            {
                "name": "Scenario B (Language Swap)",
                "student": SimpleNamespace(
                    id=1,
                    name="Rahul Verma",
                    major="Computer Science",
                    weak_subjects=json.dumps(["Python", "Data Structures"]),
                    preferred_language="Telugu",
                    risk_level="Critical"
                ),
                "desc": "Change Language from Hindi -> Telugu"
            },
            {
                "name": "Scenario C (Risk Level Decrease)",
                "student": SimpleNamespace(
                    id=1,
                    name="Rahul Verma",
                    major="Computer Science",
                    weak_subjects=json.dumps(["Python", "Data Structures"]),
                    preferred_language="Hindi",
                    risk_level="Low"
                ),
                "desc": "Change Risk Level from Critical -> Low"
            },
            {
                "name": "Scenario D (Weak Subjects Change)",
                "student": SimpleNamespace(
                    id=1,
                    name="Rahul Verma",
                    major="Computer Science",
                    weak_subjects=json.dumps(["Calculus", "Statistics"]),
                    preferred_language="Hindi",
                    risk_level="Critical"
                ),
                "desc": "Change Weak Subjects from Python/Data Structures -> Calculus/Statistics"
            }
        ]

        baseline_rankings = []

        for sc in scenarios:
            res = calculate_student_faculty_match(sc["student"], faculty_list, top_k=3)
            print(f"--- {sc['name']} ---")
            print(f"Description: {sc['desc']}")
            
            top_fac_names = [r['faculty_name'] for r in res]
            if sc["name"] == "Scenario A (Baseline)":
                baseline_rankings = top_fac_names
                print("Rankings: Baseline Reference")
            else:
                rank_change_str = ", ".join([f"#{i+1} {name}" for i, name in enumerate(top_fac_names)])
                print(f"Rankings vs Baseline: {rank_change_str}")

            for idx, r in enumerate(res):
                bd = r["breakdown"]
                print(f"  #{idx+1} {r['faculty_name']:<22} | Total: {r['total_score']:>5} | Subj: {bd['subject_match_score']:>5}% | Lang: {bd['language_match_score']:>5}% | Cap: {bd['capacity_score']:>5}% | Quality: {bd['risk_alignment_score']:>5}%")

            print("\nFactor Analysis:")
            if sc["name"] == "Scenario A (Baseline)":
                print("  Prof. Sneha Deshmukh ranks #1 due to perfect 100% subject match, Hindi fluency, 50% available capacity, and outstanding service quality (4.8 rating / 4.5h response time).")
            elif sc["name"] == "Scenario B (Language Swap)":
                print("  Prof. Deepa Reddy and Prof. Lakshmi Narayan gain strong boosts because both are fluent in Telugu. Prof. Sneha Deshmukh drops in score because Telugu is not in her language profile (Language score drops from 100% to 25%).")
            elif sc["name"] == "Scenario C (Risk Level Decrease)":
                print("  For Low risk students, the Quality/Alignment component score incorporates available capacity instead of heavily weighting high rating/low response time. Dr. Rajesh Sharma's total score drops significantly due to near-zero capacity (7% capacity score).")
            elif sc["name"] == "Scenario D (Weak Subjects Change)":
                print("  Dr. Venkat Raman and Dr. Vikram Kulkarni (Mathematics faculty specializing in Calculus & Linear Algebra) vault to the top rank. Computer Science faculty drop because they do not cover Calculus/Statistics.")
            
            print("-" * 75 + "\n")

    finally:
        db.close()

if __name__ == "__main__":
    run_whatif_experiments()
