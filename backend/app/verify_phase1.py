import sqlite3
import json

def verify():
    conn = sqlite3.connect("backend/data/edusync.db")
    cursor = conn.cursor()

    # 1. Tables check
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [t[0] for t in cursor.fetchall() if not t[0].startswith("sqlite_")]

    # 2. Counts check
    cursor.execute("SELECT COUNT(*) FROM faculty;")
    fac_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students;")
    stu_count = cursor.fetchone()[0]

    # 3. Overloaded faculty (>85%)
    cursor.execute("SELECT id, name, current_caseload, max_caseload, ROUND(CAST(current_caseload AS FLOAT)/max_caseload * 100, 1) FROM faculty WHERE CAST(current_caseload AS FLOAT)/max_caseload > 0.85;")
    overloaded = cursor.fetchall()

    # 4. Underutilized faculty (<70%)
    cursor.execute("SELECT id, name, current_caseload, max_caseload, ROUND(CAST(current_caseload AS FLOAT)/max_caseload * 100, 1) FROM faculty WHERE CAST(current_caseload AS FLOAT)/max_caseload < 0.70;")
    underutilized = cursor.fetchall()

    # 5. Demo student check
    cursor.execute("SELECT id, name, email, major, weak_subjects, preferred_language, risk_level FROM students WHERE id=1;")
    demo_stu = cursor.fetchone()

    # 6. High/Critical Risk count
    cursor.execute("SELECT COUNT(*) FROM students WHERE risk_level IN ('High', 'Critical');")
    at_risk_count = cursor.fetchone()[0]

    print("==================================================")
    print("      EDUSYNC AI — PHASE 1 VERIFICATION REPORT    ")
    print("==================================================")
    print(f"Database Path           : backend/data/edusync.db")
    print(f"Tables Present ({len(tables)})     : {', '.join(tables)}")
    print(f"Total Faculty Count     : {fac_count}")
    print(f"Total Student Count     : {stu_count}")
    print(f"Overloaded Faculty (>85%): {len(overloaded)} members")
    for f in overloaded:
        print(f"   - {f[1]} ({f[2]}/{f[3]} slots - {f[4]}%)")
    print(f"Underutilized Faculty (<70%): {len(underutilized)} members")
    for f in underutilized:
        print(f"   - {f[1]} ({f[2]}/{f[3]} slots - {f[4]}%)")
    print(f"High/Critical Risk Stus : {at_risk_count} students")
    print(f"Demo Student (ID=1)     : Name='{demo_stu[1]}', Major='{demo_stu[3]}', Weak={demo_stu[4]}, Lang='{demo_stu[5]}', Risk='{demo_stu[6]}'")
    print("==================================================")

if __name__ == "__main__":
    verify()
