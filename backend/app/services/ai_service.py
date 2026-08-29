import os
import json
from backend.app.config import settings

def generate_ai_response(prompt: str, system_instruction: str = "") -> str:
    """
    Calls Google Gemini API if GEMINI_API_KEY is configured.
    Otherwise, returns empty string so caller can use fallback logic.
    """
    api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
    
    if not api_key:
        return ""

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        
        full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt
        )
        if response and response.text:
            return response.text.strip()
    except Exception as e:
        print(f"[AI Service Warning] Gemini API call failed: {e}. Utilizing local fallback engine.")
        return ""

    return ""
