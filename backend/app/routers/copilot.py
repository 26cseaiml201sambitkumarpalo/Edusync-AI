from fastapi import APIRouter
from backend.app.schemas import CopilotChatRequest, CopilotChatResponse
from backend.app.services.copilot_service import answer_faculty_question

router = APIRouter(prefix="/api/copilot", tags=["Copilot"])

@router.post("/chat", response_model=CopilotChatResponse)
def copilot_chat(req: CopilotChatRequest):
    if not req.question or not req.question.strip():
        return CopilotChatResponse(
            answer="Please ask a question regarding faculty onboarding, workload policy, or student support procedures.",
            source_policies=[],
            used_gemini=False
        )

    res = answer_faculty_question(req.question.strip())
    return CopilotChatResponse(
        answer=res["answer"],
        source_policies=res["source_policies"],
        used_gemini=res["used_gemini"]
    )
