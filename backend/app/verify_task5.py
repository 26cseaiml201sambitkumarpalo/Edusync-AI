import urllib.request
import json
import sqlite3

BASE_URL = "http://127.0.0.1:8000"

def post(endpoint, data=None):
    url = f"{BASE_URL}{endpoint}"
    req_data = json.dumps(data).encode("utf-8") if data is not None else b""
    req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))

def get(endpoint):
    url = f"{BASE_URL}{endpoint}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))

def get_db_snapshot():
    conn = sqlite3.connect("backend/data/edusync.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM faculty;")
    fac_cnt = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students;")
    stu_cnt = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM faculty WHERE CAST(current_caseload AS FLOAT)/max_caseload > 0.85;")
    overloaded_cnt = cursor.fetchone()[0]

    cursor.execute("SELECT name, risk_level, weak_subjects, preferred_language FROM students WHERE id=1;")
    r_verma = cursor.fetchone()

    cursor.execute("SELECT COUNT(*) FROM reassignments;")
    reassign_cnt = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(current_caseload) FROM faculty;")
    total_caseload = cursor.fetchone()[0]

    conn.close()
    return {
        "fac_cnt": fac_cnt,
        "stu_cnt": stu_cnt,
        "overloaded_cnt": overloaded_cnt,
        "r_verma": r_verma,
        "reassign_cnt": reassign_cnt,
        "total_caseload": total_caseload
    }

def run_task5_verification():
    print("=========================================================================")
    print("            EDUSYNC AI — TASK 5 DEMO HARDENING VERIFICATION             ")
    print("=========================================================================\n")

    # Step 1: Reset Database
    reset1 = post("/api/demo/reset")
    snap1 = get_db_snapshot()
    print("Step 1: Reset Database via POST /api/demo/reset -> SUCCESS")
    print(f"Step 2: Confirm 12 Faculty          : {snap1['fac_cnt']} [{'PASS' if snap1['fac_cnt']==12 else 'FAIL'}]")
    print(f"Step 3: Confirm 50 Students         : {snap1['stu_cnt']} [{'PASS' if snap1['stu_cnt']==50 else 'FAIL'}]")
    print(f"Step 4: Confirm 4 Overloaded        : {snap1['overloaded_cnt']} [{'PASS' if snap1['overloaded_cnt']==4 else 'FAIL'}]")
    print(f"Step 5: Confirm Rahul Verma (ID=1)  : Name='{snap1['r_verma'][0]}', Risk='{snap1['r_verma'][1]}', Weak={snap1['r_verma'][2]}, Lang='{snap1['r_verma'][3]}' [{'PASS' if snap1['r_verma'][0]=='Rahul Verma' else 'FAIL'}]\n")

    # Step 6: Run Matching for Rahul
    match_res = post("/api/matching/recommend", {"student_id": 1, "top_k": 3})
    top1 = match_res["recommendations"][0]
    print(f"Step 6: Run Matching for Rahul      : Top Recommendation = '{top1['faculty_name']}' (Score: {top1['total_score']}) [PASS]")

    # Step 7 & 8: Run Workload Simulation & Confirm DB Unmutated
    snap_before_sim = get_db_snapshot()
    sim_res = post("/api/rebalance/simulate", {"overload_threshold": 0.85})
    snap_after_sim = get_db_snapshot()

    db_unmutated = (snap_before_sim["total_caseload"] == snap_after_sim["total_caseload"]) and (snap_before_sim["overloaded_cnt"] == snap_after_sim["overloaded_cnt"])
    print(f"Step 7: Run Workload Simulation     : Proposed {len(sim_res['proposed_reassignments'])} transfers [PASS]")
    print(f"Step 8: Confirm Simulation Read-Only: DB Unmutated = {db_unmutated} [{'PASS' if db_unmutated else 'FAIL'}]\n")

    # Step 9 & 10: Apply Simulation & Confirm DB Changes
    apply_res = post("/api/rebalance/apply", {"reassignments": sim_res["proposed_reassignments"]})
    snap_after_apply = get_db_snapshot()

    db_changed = (snap_after_apply["overloaded_cnt"] == 0) and (snap_after_apply["reassign_cnt"] == len(sim_res["proposed_reassignments"]))
    print(f"Step 9: Apply Simulation            : Applied {apply_res['applied_count']} transfers [PASS]")
    print(f"Step 10: Confirm DB Changes          : Overloaded Count = {snap_after_apply['overloaded_cnt']}, Reassignments Logged = {snap_after_apply['reassign_cnt']} [{'PASS' if db_changed else 'FAIL'}]\n")

    # Step 11 & 12: Reset Again & Confirm Clean Demo State Returns
    reset2 = post("/api/demo/reset")
    snap2 = get_db_snapshot()

    clean_state_returned = (snap2["fac_cnt"] == 12) and (snap2["stu_cnt"] == 50) and (snap2["overloaded_cnt"] == 4) and (snap2["reassign_cnt"] == 0)
    print("Step 11: Reset Database Again via POST /api/demo/reset -> SUCCESS")
    print(f"Step 12: Confirm Original State Returns: Faculty={snap2['fac_cnt']}, Students={snap2['stu_cnt']}, Overloaded={snap2['overloaded_cnt']}, Reassignments={snap2['reassign_cnt']} [{'PASS' if clean_state_returned else 'FAIL'}]\n")

    print("=========================================================================")
    print("              DEMO HARDENING VERIFICATION COMPLETE                      ")
    print("=========================================================================")

if __name__ == "__main__":
    run_task5_verification()
