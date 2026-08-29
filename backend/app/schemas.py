from typing import List, Optional, Any
from pydantic import BaseModel, Field

class FacultySchema(BaseModel):
    id: int
    name: str
    email: str
    department: str
    expertise_subjects: List[str]
    languages: List[str]
    max_caseload: int
    current_caseload: int
    capacity_ratio: float
    is_overloaded: bool
    rating: float
    avg_response_time_hrs: float
    onboarding_status: str

    class Config:
        from_attributes = True

class StudentSchema(BaseModel):
    id: int
    name: str
    email: str
    year: int
    major: str
    weak_subjects: List[str]
    preferred_language: str
    risk_level: str
    assigned_faculty_id: Optional[int] = None
    assigned_faculty_name: Optional[str] = None
    engagement_score: float

    class Config:
        from_attributes = True

class MatchRequest(BaseModel):
    student_id: int
    top_k: int = 3

class ScoreBreakdown(BaseModel):
    subject_match_score: float
    language_match_score: float
    capacity_score: float
    risk_alignment_score: float

class MatchResult(BaseModel):
    faculty_id: int
    faculty_name: str
    department: str
    total_score: float
    matched_subjects: List[str]
    languages: List[str]
    current_caseload: int
    max_caseload: int
    breakdown: ScoreBreakdown
    explanation: str

class MatchResponse(BaseModel):
    student: StudentSchema
    recommendations: List[MatchResult]

class RebalanceSimulateRequest(BaseModel):
    overload_threshold: float = 0.85

class ReassignmentItem(BaseModel):
    student_id: int
    student_name: str
    from_faculty_id: int
    from_faculty_name: str
    to_faculty_id: int
    to_faculty_name: str
    reason: str

class WorkloadMetrics(BaseModel):
    overloaded_faculty_count: int
    underutilized_faculty_count: int
    avg_caseload: float
    caseload_std_dev: float
    utilization_distribution: List[dict]
    transferred_students_count: int

class RebalanceSimulateResponse(BaseModel):
    before_metrics: WorkloadMetrics
    after_metrics: WorkloadMetrics
    proposed_reassignments: List[ReassignmentItem]

class RebalanceApplyRequest(BaseModel):
    reassignments: List[ReassignmentItem]

class PerformanceRiskItem(BaseModel):
    faculty_id: int
    faculty_name: str
    department: str
    current_caseload: int
    max_caseload: int
    avg_response_time_hrs: float
    rating: float
    onboarding_status: str
    risk_score: float
    risk_level: str  # Low, Medium, High, Critical
    contributing_factors: List[str]
    recommended_intervention: str

class InterveneRequest(BaseModel):
    faculty_id: int
    intervention_type: str

class CopilotChatRequest(BaseModel):
    question: str

class CopilotChatResponse(BaseModel):
    answer: str
    source_policies: List[str]
    used_gemini: bool
