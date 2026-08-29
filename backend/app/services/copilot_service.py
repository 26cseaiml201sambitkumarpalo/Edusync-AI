import os
import json
from typing import Dict, Any, List
from backend.app.services.ai_service import generate_ai_response

POLICY_KB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "policy_kb.json")

def load_policy_kb() -> List[Dict[str, Any]]:
    if not os.path.exists(POLICY_KB_PATH):
        return []
    with open(POLICY_KB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def retrieve_relevant_policies(question: str, policies: List[Dict[str, Any]], top_k: int = 3) -> List[Dict[str, Any]]:
    q_words = set(question.lower().split())
    scored_policies = []

    for p in policies:
        title = p.get("topic") or p.get("title") or ""
        content = p.get("answer") or p.get("content") or ""
        q_text = p.get("question") or ""
        keywords = " ".join(p.get("keywords", [])) if isinstance(p.get("keywords"), list) else str(p.get("keywords", ""))

        p_text = f"{title} {content} {q_text} {keywords}".lower()
        
        # Count overlapping keyword occurrences
        score = sum(1 for w in q_words if len(w) > 2 and w in p_text)
        if score > 0:
            scored_policies.append((score, p))

    scored_policies.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in scored_policies[:top_k]]

def answer_faculty_question(question: str) -> Dict[str, Any]:
    policies = load_policy_kb()
    relevant_p = retrieve_relevant_policies(question, policies)

    if not relevant_p:
        # Default top 2 general policies if no keywords match
        relevant_p = policies[:2]

    context_str = ""
    source_titles = []

    for p in relevant_p:
        title = p.get("topic") or p.get("title") or "University Policy"
        ans = p.get("answer") or p.get("content") or ""
        context_str += f"- {title}: {ans}\n"
        source_titles.append(title)

    # Try Gemini API first
    system_instruction = (
        "You are EduSync AI Copilot, an intelligent faculty lifecycle and onboarding assistant for university administrators and professors. "
        "Answer the user question concisely based strictly on the university policies provided below. "
        "Provide direct actionable steps."
    )
    
    prompt = f"University Policy Context:\n{context_str}\n\nUser Question:\n{question}"

    ai_answer = generate_ai_response(prompt, system_instruction)

    if ai_answer:
        return {
            "answer": ai_answer,
            "source_policies": source_titles,
            "used_gemini": True
        }

    # Deterministic Local Fallback Answer Engine
    fallback_answer = f"Based on EduSync University Policy guidelines:\n\n"
    for p in relevant_p:
        title = p.get("topic") or p.get("title") or "University Policy"
        ans = p.get("answer") or p.get("content") or ""
        fallback_answer += f"📌 **{title}**:\n{ans}\n\n"

    fallback_answer += "For further assistance, please contact your Department Chair or submit a request through the EduSync Admin Center."

    return {
        "answer": fallback_answer.strip(),
        "source_policies": source_titles,
        "used_gemini": False
    }
