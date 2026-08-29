import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.app.database import Base

class Faculty(Base):
    __tablename__ = "faculty"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    department = Column(String, nullable=False)
    expertise_subjects = Column(Text, nullable=False)  # JSON list string e.g. ["Python", "Algorithms"]
    languages = Column(Text, nullable=False)           # JSON list string e.g. ["English", "Hindi"]
    max_caseload = Column(Integer, default=30)
    current_caseload = Column(Integer, default=0)
    rating = Column(Float, default=4.5)
    avg_response_time_hrs = Column(Float, default=12.0)
    onboarding_status = Column(String, default="Completed")  # Completed, In Progress, Pending
    joining_date = Column(String, nullable=True)

    students = relationship("Student", back_populates="assigned_faculty")

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    year = Column(Integer, nullable=False)
    major = Column(String, nullable=False)
    weak_subjects = Column(Text, nullable=False)        # JSON list string e.g. ["Calculus"]
    preferred_language = Column(String, nullable=False)
    risk_level = Column(String, default="Low")          # Low, Medium, High, Critical
    assigned_faculty_id = Column(Integer, ForeignKey("faculty.id"), nullable=True)
    engagement_score = Column(Float, default=80.0)

    assigned_faculty = relationship("Faculty", back_populates="students")

class Reassignment(Base):
    __tablename__ = "reassignments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    from_faculty_id = Column(Integer, ForeignKey("faculty.id"), nullable=False)
    to_faculty_id = Column(Integer, ForeignKey("faculty.id"), nullable=False)
    reason = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Intervention(Base):
    __tablename__ = "interventions"

    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("faculty.id"), nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_factors = Column(Text, nullable=False)          # JSON string
    recommended_action = Column(Text, nullable=False)
    status = Column(String, default="Recommended")       # Recommended, Applied, Dismissed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
