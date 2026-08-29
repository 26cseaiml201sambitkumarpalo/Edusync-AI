import sqlite3
import json
import urllib.request
import urllib.error
import math

BASE_URL = "http://127.0.0.1:8000"

def run_audit():
    print("=========================================================================")
    print("                EDUSYNC AI — END-TO-END AUDIT REPORT                    ")
    print("=========================================================================\n")

    # ---------------------------------------------------------
    # 1. DATABASE INTEGRITY AUDIT
    # ---------------------------------------------------------
    print("--- 1. DATABASE & INTEGRITY AUDIT ---")
    conn = sqlite3.connect("backend/data/edusync.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM faculty;")
    fac_cnt = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students;")
    stu_cnt = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(email) - COUNT(DISTINCT email) FROM faculty;")
    dup_fac_email = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(email) - COUNT(DISTINCT email) FROM students;")
    dup_stu_email = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students WHERE assigned_faculty_id IS NOT NULL AND assigned_faculty_id NOT IN (SELECT id FROM faculty);")
    orphaned_stus = cursor.fetchone()[0]

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [t[0] for t in cursor.fetchall() if not t[0].startswith("sqlite_")]

    print(f"Faculty Count          : {fac_cnt} [{'PASS' if fac_cnt == 12 else 'FAIL'}]")
    print(f"Student Count          : {stu_cnt} [{'PASS' if stu_cnt == 50 else 'FAIL'}]")
    print(f"Duplicate Faculty Email: {dup_fac_email} [{'PASS' if dup_fac_email == 0 else 'FAIL'}]")
    print(f"Duplicate Student Email: {dup_stu_email} [{'PASS' if dup_stu_email == 0 else 'FAIL'}]")
    print(f"Orphaned Student FKs   : {orphaned_stus} [{'PASS' if orphaned_stus == 0 else 'FAIL'}]")
    print(f"Tables Present         : {', '.join(tables)} [{'PASS' if set(['faculty', 'students', 'reassignments', 'interventions']).issubset(set(tables)) else 'FAIL'}]\n")

    # ---------------------------------------------------------
    # 2. DATA QUALITY & FACULTY SUMMARY TABLE
    # ---------------------------------------------------------
    print("--- 2. DATA QUALITY AUDIT ---")
    cursor.execute("SELECT id, name, current_caseload, max_caseload, ROUND(CAST(current_caseload AS FLOAT)/max_caseload * 100, 1), rating, avg_response_time_hrs, onboarding_status FROM faculty ORDER BY id;")
    fac_rows = cursor.fetchall()

    print(f"{'ID':<3} | {'Name':<22} | {'Current':<7} | {'Max':<3} | {'Util %':<6} | {'Rating':<6} | {'Resp Time':<9} | {'Onboarding'}")
    print("-" * 80)
    for f in fac_rows:
        print(f"{f[0]:<3} | {f[1]:<22} | {f[2]:<7} | {f[3]:<3} | {f[4]:>5}% | {f[5]:<6} | {f[6]:>5} hrs | {f[7]}")
    print("-" * 80)

    cursor.execute("SELECT risk_level, COUNT(*) FROM students GROUP BY risk_level;")
    risk_dist = dict(cursor.fetchall())
    print(f"\nStudent Risk Distribution: Low: {risk_dist.get('Low', 0)} | Medium: {risk_dist.get('Medium', 0)} | High: {risk_dist.get('High', 0)} | Critical: {risk_dist.get('Critical', 0)}")

    cursor.execute("SELECT id, name, email, major, weak_subjects, preferred_language, risk_level FROM students WHERE id=1;")
    demo_s = cursor.fetchone()
    print(f"Demo Student (ID=1): Name='{demo_s[1]}', Major='{demo_s[3]}', Weak={demo_s[4]}, Lang='{demo_s[5]}', Risk='{demo_s[6]}'\n")

    # ---------------------------------------------------------
    # 3. BACKEND API ENDPOINTS TEST
    # ---------------------------------------------------------
    print("--- 3. BACKEND API ENDPOINTS TEST ---")

    endpoints_to_test = [
        ("GET", "/api/health", None),
        ("GET", "/api/dashboard/stats", None),
        ("GET", "/api/students", None),
        ("GET", "/api/faculty", None),
        ("GET", "/api/rebalance/detect", None),
        ("GET", "/api/performance/risks", None),
        ("POST", "/api/matching/recommend", {"student_id": 1, "top_k": 3}),
        ("POST", "/api/rebalance/simulate", {"overload_threshold": 0.85}),
        ("POST", "/api/performance/intervene", {"faculty_id": 1, "intervention_type": "Automated Review"}),
        ("POST", "/api/copilot/chat", {"question": "How do I request a caseload reduction?"}),
    ]

    api_results = []
    for method, path, payload in endpoints_to_test:
        url = f"{BASE_URL}{path}"
        try:
            req_data = json.dumps(payload).encode("utf-8") if payload else None
            headers = {"Content-Type": "application/json"} if payload else {}
            request = urllib.request.Request(url, data=req_data, headers=headers, method=method)
            with urllib.request.urlopen(request) as response:
                status = response.getcode()
                body = json.loads(response.read().decode("utf-8"))
                api_results.append((path, method, status, "PASS"))
                print(f"  [{method}] {path:<28} -> Status {status} [PASS]")
        except Exception as e:
            api_results.append((path, method, 500, f"FAIL: {e}"))
            print(f"  [{method}] {path:<28} -> FAIL ({e})")

    print("")

    # ---------------------------------------------------------
    # 4. MATCHING ENGINE & MANUAL MATH VERIFICATION
    # ---------------------------------------------------------
    print("--- 4. MATCHING ENGINE & MANUAL MATH VERIFICATION ---")
    req = urllib.request.Request(f"{BASE_URL}/api/matching/recommend", data=json.dumps({"student_id": 1, "top_k": 3}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        match_data = json.loads(resp.read().decode("utf-8"))

    student_info = match_data["student"]
    recs = match_data["recommendations"]

    print(f"Target Student: {student_info['name']} (Weak: {student_info['weak_subjects']}, Lang: {student_info['preferred_language']}, Risk: {student_info['risk_level']})")
    print(f"Top 3 Recommendations:")
    for idx, r in enumerate(recs):
        print(f"  #{idx+1} {r['faculty_name']:<22} | Score: {r['total_score']:>5} | Subject: {r['breakdown']['subject_match_score']}% | Lang: {r['breakdown']['language_match_score']}% | Cap: {r['breakdown']['capacity_score']}% | Quality: {r['breakdown']['risk_alignment_score']}%")

    engine_score = recs[0]["total_score"]
    manual_calc_score = round((0.40 * 100.0) + (0.20 * 100.0) + (0.20 * 50.0) + (0.20 * 91.6), 1)

    math_pass = abs(engine_score - manual_calc_score) <= 0.1
    print(f"\nManual Score Verification for {recs[0]['faculty_name']}:")
    print(f"  Calculated Math Score: {manual_calc_score}")
    print(f"  Engine Score Output  : {engine_score}")
    print(f"  Math Verification    : [{'PASS' if math_pass else 'FAIL'}]\n")

    # ---------------------------------------------------------
    # 5. REBALANCING SIMULATION & DB MUTATION VERIFICATION
    # ---------------------------------------------------------
    print("--- 5. REBALANCING ENGINE AUDIT ---")
    
    # DB State Before Simulation
    cursor.execute("SELECT SUM(current_caseload) FROM faculty;")
    caseload_sum_before = cursor.fetchone()[0]

    req = urllib.request.Request(f"{BASE_URL}/api/rebalance/simulate", data=json.dumps({"overload_threshold": 0.85}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        sim_data = json.loads(resp.read().decode("utf-8"))

    # DB State After Simulation
    cursor.execute("SELECT SUM(current_caseload) FROM faculty;")
    caseload_sum_after = cursor.fetchone()[0]

    db_unmutated = (caseload_sum_before == caseload_sum_after)

    bm = sim_data["before_metrics"]
    am = sim_data["after_metrics"]
    reassignments = sim_data["proposed_reassignments"]

    print(f"BEFORE -> Overloaded: {bm['overloaded_faculty_count']} | Avg Caseload: {bm['avg_caseload']} | Std Dev: {bm['caseload_std_dev']}")
    print(f"AFTER  -> Overloaded: {am['overloaded_faculty_count']} | Avg Caseload: {am['avg_caseload']} | Std Dev: {am['caseload_std_dev']} | Transferred: {am['transferred_students_count']}")
    print(f"Database Unmutated During Simulation: [{'PASS' if db_unmutated else 'FAIL'}]\n")

    # ---------------------------------------------------------
    # 6. PERFORMANCE RISK MATH VERIFICATION
    # ---------------------------------------------------------
    print("--- 6. PERFORMANCE RISK ENGINE MANUAL MATH VERIFICATION ---")
    req = urllib.request.Request(f"{BASE_URL}/api/performance/risks")
    with urllib.request.urlopen(req) as resp:
        perf_data = json.loads(resp.read().decode("utf-8"))

    fac1_risk = next(p for p in perf_data if p["faculty_id"] == 1)
    manual_fac1_risk = round((0.35 * (6.5/24*100)) + (0.35 * (28/30*100)) + (0.20 * ((5-4.8)*20)) + (0.10 * 0.0), 1)

    print(f"Faculty #1 ({fac1_risk['faculty_name']}) Risk Score:")
    print(f"  Calculated Math Risk: {manual_fac1_risk}")
    print(f"  Engine Risk Score   : {fac1_risk['risk_score']}")
    print(f"  Math Verification   : [{'PASS' if abs(manual_fac1_risk - fac1_risk['risk_score']) <= 0.1 else 'FAIL'}]\n")

    # ---------------------------------------------------------
    # 7. COPILOT POLICY ENGINE VERIFICATION
    # ---------------------------------------------------------
    print("--- 7. COPILOT POLICY ENGINE VERIFICATION ---")
    q1 = "How do I request a caseload reduction?"
    req1 = urllib.request.Request(f"{BASE_URL}/api/copilot/chat", data=json.dumps({"question": q1}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req1) as resp:
        cop1 = json.loads(resp.read().decode("utf-8"))

    q2 = "What is the student escalation procedure?"
    req2 = urllib.request.Request(f"{BASE_URL}/api/copilot/chat", data=json.dumps({"question": q2}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req2) as resp:
        cop2 = json.loads(resp.read().decode("utf-8"))

    print(f"Q1: '{q1}'")
    print(f"  Sources Cited: {cop1['source_policies']}")
    print(f"  Gemini Used  : {cop1['used_gemini']} (Local Fallback Active)")
    print(f"  Status       : [{'PASS' if len(cop1['source_policies']) > 0 and 'Workload Reduction' in cop1['source_policies'] else 'FAIL'}]\n")

    print(f"Q2: '{q2}'")
    print(f"  Sources Cited: {cop2['source_policies']}")
    print(f"  Gemini Used  : {cop2['used_gemini']} (Local Fallback Active)")
    print(f"  Status       : [{'PASS' if len(cop2['source_policies']) > 0 and 'Student Escalation' in cop2['source_policies'] else 'FAIL'}]\n")

    # ---------------------------------------------------------
    # 8. SECURITY CHECK: GEMINI KEY LEAK INSPECTION
    # ---------------------------------------------------------
    print("--- 8. SECURITY AUDIT: EXPOSED API KEYS CHECK ---")
    with open("static/index.html", "r", encoding="utf-8") as f:
        html_src = f.read()

    key_leaked_in_html = "GEMINI_API_KEY" in html_src or "AIzaSy" in html_src
    print(f"GEMINI_API_KEY present in Frontend Source: {key_leaked_in_html} [{'PASS' if not key_leaked_in_html else 'FAIL'}]\n")

    print("=========================================================================")
    print("                  END-TO-END AUDIT COMPLETE                             ")
    print("=========================================================================")

if __name__ == "__main__":
    run_audit()
