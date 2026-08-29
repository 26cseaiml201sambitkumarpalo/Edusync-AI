import json
import random
from sqlalchemy.orm import Session
from backend.app.database import engine, Base, SessionLocal
from backend.app.models import Faculty, Student, Reassignment, Intervention

FACULTY_DATA = [
    {
        "id": 1,
        "name": "Dr. Rajesh Sharma",
        "email": "rajesh.sharma@edusync.edu",
        "department": "Computer Science",
        "expertise_subjects": ["Python", "Data Structures", "Algorithms"],
        "languages": ["English", "Hindi"],
        "max_caseload": 30,
        "current_caseload": 28,  # Overloaded (93.3%)
        "rating": 4.8,
        "avg_response_time_hrs": 6.5,
        "onboarding_status": "Completed",
        "joining_date": "2021-08-15"
    },
    {
        "id": 2,
        "name": "Prof. Ananya Sen",
        "email": "ananya.sen@edusync.edu",
        "department": "Computer Science",
        "expertise_subjects": ["Database Systems", "Web Dev", "Python"],
        "languages": ["English", "Bengali", "Hindi"],
        "max_caseload": 25,
        "current_caseload": 24,  # Overloaded (96.0%)
        "rating": 4.6,
        "avg_response_time_hrs": 18.0,
        "onboarding_status": "Completed",
        "joining_date": "2022-01-10"
    },
    {
        "id": 3,
        "name": "Dr. Venkat Raman",
        "email": "venkat.raman@edusync.edu",
        "department": "Mathematics",
        "expertise_subjects": ["Calculus", "Linear Algebra"],
        "languages": ["English", "Tamil", "Telugu"],
        "max_caseload": 30,
        "current_caseload": 12,  # Underutilized (40.0%)
        "rating": 4.4,
        "avg_response_time_hrs": 8.0,
        "onboarding_status": "Completed",
        "joining_date": "2020-07-01"
    },
    {
        "id": 4,
        "name": "Prof. Sunita Patil",
        "email": "sunita.patil@edusync.edu",
        "department": "Data Science",
        "expertise_subjects": ["Machine Learning", "Python", "Linear Algebra"],
        "languages": ["English", "Marathi", "Hindi"],
        "max_caseload": 30,
        "current_caseload": 27,  # Overloaded (90.0%)
        "rating": 3.9,
        "avg_response_time_hrs": 22.0,  # High risk
        "onboarding_status": "In Progress",
        "joining_date": "2024-06-01"
    },
    {
        "id": 5,
        "name": "Dr. Amitav Roy",
        "email": "amitav.roy@edusync.edu",
        "department": "Computer Science",
        "expertise_subjects": ["Operating Systems", "Data Structures"],
        "languages": ["English", "Hindi"],
        "max_caseload": 25,
        "current_caseload": 10,  # Underutilized (40.0%)
        "rating": 4.7,
        "avg_response_time_hrs": 5.0,
        "onboarding_status": "Completed",
        "joining_date": "2019-09-15"
    },
    {
        "id": 6,
        "name": "Prof. Lakshmi Narayan",
        "email": "lakshmi.narayan@edusync.edu",
        "department": "Data Science",
        "expertise_subjects": ["Machine Learning", "Database Systems"],
        "languages": ["English", "Telugu", "Hindi"],
        "max_caseload": 30,
        "current_caseload": 14,  # Underutilized (46.7%)
        "rating": 4.9,
        "avg_response_time_hrs": 4.0,
        "onboarding_status": "Completed",
        "joining_date": "2021-01-20"
    },
    {
        "id": 7,
        "name": "Dr. Vikram Kulkarni",
        "email": "vikram.kulkarni@edusync.edu",
        "department": "Mathematics",
        "expertise_subjects": ["Calculus", "Linear Algebra", "Algorithms"],
        "languages": ["English", "Marathi"],
        "max_caseload": 25,
        "current_caseload": 11,  # Underutilized (44.0%)
        "rating": 4.5,
        "avg_response_time_hrs": 9.5,
        "onboarding_status": "Completed",
        "joining_date": "2023-03-12"
    },
    {
        "id": 8,
        "name": "Prof. Deepa Reddy",
        "email": "deepa.reddy@edusync.edu",
        "department": "Computer Science",
        "expertise_subjects": ["Web Dev", "Python"],
        "languages": ["English", "Telugu"],
        "max_caseload": 30,
        "current_caseload": 28,  # Overloaded (93.3%)
        "rating": 3.7,
        "avg_response_time_hrs": 25.0,  # High risk
        "onboarding_status": "Pending",
        "joining_date": "2024-08-01"
    },
    {
        "id": 9,
        "name": "Dr. Manoj Kumar",
        "email": "manoj.kumar@edusync.edu",
        "department": "Computer Science",
        "expertise_subjects": ["Operating Systems", "Python", "Database Systems"],
        "languages": ["English", "Hindi"],
        "max_caseload": 25,
        "current_caseload": 12,  # Underutilized (48.0%)
        "rating": 4.3,
        "avg_response_time_hrs": 11.0,
        "onboarding_status": "Completed",
        "joining_date": "2022-11-05"
    },
    {
        "id": 10,
        "name": "Prof. Sneha Deshmukh",
        "email": "sneha.deshmukh@edusync.edu",
        "department": "Data Science",
        "expertise_subjects": ["Machine Learning", "Python", "Data Structures"],
        "languages": ["English", "Marathi", "Hindi"],
        "max_caseload": 30,
        "current_caseload": 15,  # Moderate capacity (50.0%)
        "rating": 4.8,
        "avg_response_time_hrs": 4.5,
        "onboarding_status": "Completed",
        "joining_date": "2023-01-15"
    },
    {
        "id": 11,
        "name": "Dr. Karthik Sundaram",
        "email": "karthik.sundaram@edusync.edu",
        "department": "Mathematics",
        "expertise_subjects": ["Calculus", "Linear Algebra"],
        "languages": ["English", "Tamil"],
        "max_caseload": 25,
        "current_caseload": 9,  # Underutilized (36.0%)
        "rating": 4.6,
        "avg_response_time_hrs": 7.0,
        "onboarding_status": "Completed",
        "joining_date": "2021-09-01"
    },
    {
        "id": 12,
        "name": "Prof. Priyanka Ghosh",
        "email": "priyanka.ghosh@edusync.edu",
        "department": "Computer Science",
        "expertise_subjects": ["Web Dev", "Data Structures", "Python"],
        "languages": ["English", "Bengali", "Hindi"],
        "max_caseload": 30,
        "current_caseload": 13,  # Underutilized (43.3%)
        "rating": 4.5,
        "avg_response_time_hrs": 8.5,
        "onboarding_status": "Completed",
        "joining_date": "2023-07-20"
    }
]

STUDENT_FIRST_NAMES = ["Aarav", "Aditi", "Rohan", "Priya", "Karan", "Meera", "Siddharth", "Kavya", "Rahul", "Ananya", "Arjun", "Neha", "Dev", "Isha", "Vivek", "Tanvi", "Nikhil", "Riya", "Varun", "Pooja", "Shreyas", "Divya", "Akash", "Swati", "Manish"]
STUDENT_LAST_NAMES = ["Patel", "Sharma", "Verma", "Rao", "Joshi", "Gupta", "Nair", "Choudhury", "Desai", "Singh", "Reddy", "Kulkarni", "Mehta", "Banerjee", "Bhat"]

MAJORS = ["Computer Science", "Data Science", "Mathematics", "Information Technology"]
SUBJECT_POOL = ["Python", "Data Structures", "Algorithms", "Calculus", "Linear Algebra", "Machine Learning", "Web Dev", "Database Systems", "Operating Systems"]
LANGUAGES_POOL = ["Hindi", "English", "Telugu", "Tamil", "Marathi", "Bengali"]
RISK_LEVELS = ["Low", "Low", "Low", "Medium", "Medium", "High", "Critical"]

def seed_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        # Seed Faculty
        faculty_objs = []
        for f in FACULTY_DATA:
            fac = Faculty(
                id=f["id"],
                name=f["name"],
                email=f["email"],
                department=f["department"],
                expertise_subjects=json.dumps(f["expertise_subjects"]),
                languages=json.dumps(f["languages"]),
                max_caseload=f["max_caseload"],
                current_caseload=f["current_caseload"],
                rating=f["rating"],
                avg_response_time_hrs=f["avg_response_time_hrs"],
                onboarding_status=f["onboarding_status"],
                joining_date=f["joining_date"]
            )
            db.add(fac)
            faculty_objs.append(fac)
        db.commit()

        # Faculty assignments map based on initial caseloads
        # Total initial caseload = 28+24+12+27+10+14+11+28+12+15+9+13 = 203.
        # We will distribute 50 representative students across the 12 faculty based on their relative caseloads.
        fac_caseload_targets = {f["id"]: f["current_caseload"] for f in FACULTY_DATA}
        
        # Seed 50 Students
        random.seed(42)  # Deterministic seed for reproducible demo
        
        # High/Critical risk student specs to guarantee rich demo cases
        special_students = [
            {"id": 1, "name": "Rahul Verma", "major": "Computer Science", "weak": ["Python", "Data Structures"], "lang": "Hindi", "risk": "Critical", "fac_id": 1, "eng": 38.0},
            {"id": 2, "name": "Priya Nair", "major": "Data Science", "weak": ["Machine Learning", "Linear Algebra"], "lang": "Marathi", "risk": "High", "fac_id": 4, "eng": 45.0},
            {"id": 3, "name": "Karthik Rao", "major": "Computer Science", "weak": ["Web Dev", "Database Systems"], "lang": "Telugu", "risk": "High", "fac_id": 8, "eng": 42.0},
            {"id": 4, "name": "Subhash Banerjee", "major": "Computer Science", "weak": ["Operating Systems", "Algorithms"], "lang": "Bengali", "risk": "Critical", "fac_id": 2, "eng": 32.0},
            {"id": 5, "name": "Divya Kulkarni", "major": "Mathematics", "weak": ["Calculus", "Linear Algebra"], "lang": "Marathi", "risk": "Medium", "fac_id": 7, "eng": 68.0},
        ]

        for s_spec in special_students:
            student = Student(
                id=s_spec["id"],
                name=s_spec["name"],
                email=f"{s_spec['name'].lower().replace(' ', '.')}@student.edusync.edu",
                year=random.choice([1, 2, 3, 4]),
                major=s_spec["major"],
                weak_subjects=json.dumps(s_spec["weak"]),
                preferred_language=s_spec["lang"],
                risk_level=s_spec["risk"],
                assigned_faculty_id=s_spec["fac_id"],
                engagement_score=s_spec["eng"]
            )
            db.add(student)

        # Generate remaining 45 students
        for sid in range(6, 51):
            fname = random.choice(STUDENT_FIRST_NAMES)
            lname = random.choice(STUDENT_LAST_NAMES)
            sname = f"{fname} {lname}"
            email = f"{fname.lower()}.{lname.lower()}{sid}@student.edusync.edu"
            major = random.choice(MAJORS)
            weak = random.sample(SUBJECT_POOL, k=random.randint(1, 3))
            lang = random.choice(LANGUAGES_POOL)
            risk = random.choice(RISK_LEVELS)
            eng_score = round(random.uniform(40.0, 95.0), 1)
            
            # Weighted random selection of assigned faculty
            assigned_fac = random.choice(faculty_objs)

            student = Student(
                id=sid,
                name=sname,
                email=email,
                year=random.choice([1, 2, 3, 4]),
                major=major,
                weak_subjects=json.dumps(weak),
                preferred_language=lang,
                risk_level=risk,
                assigned_faculty_id=assigned_fac.id,
                engagement_score=eng_score
            )
            db.add(student)

        db.commit()
        print("Successfully seeded database with 12 faculty and 50 students!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
