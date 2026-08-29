import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from backend.app.database import engine, Base, SessionLocal
from backend.app.models import Faculty, Student
from backend.app.seed import seed_database
from backend.app.routers import (
    dashboard,
    students,
    faculty,
    matching,
    rebalance,
    performance,
    copilot,
    demo
)

# Initialize FastAPI App
app = FastAPI(
    title="EduSync AI — Faculty Lifecycle & Student Support Optimization Platform",
    description="Deterministic AI-powered university operations management system.",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database & Seed ONLY IF Empty
@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        faculty_count = db.query(Faculty).count()
        student_count = db.query(Student).count()
        if faculty_count == 0 or student_count == 0:
            print("[EduSync Engine] Database empty. Seeding initial 12 faculty and 50 student records...")
            seed_database()
        else:
            print(f"[EduSync Engine] Database loaded successfully: {faculty_count} faculty, {student_count} students. (Normal startup - DB preserved)")
    finally:
        db.close()

# Health Endpoint
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "EduSync AI Backend Engine",
        "version": "1.0.0"
    }

# Include API Routers
app.include_router(dashboard.router)
app.include_router(students.router)
app.include_router(faculty.router)
app.include_router(matching.router)
app.include_router(rebalance.router)
app.include_router(performance.router)
app.include_router(copilot.router)
app.include_router(demo.router)

# Static Files & SPA Routing
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "static")
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    if full_path.startswith("api/"):
        return JSONResponse(status_code=404, content={"detail": "API endpoint not found"})

    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return JSONResponse(status_code=200, content={"message": "EduSync AI API Running."})
