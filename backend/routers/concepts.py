"""
Concepts router — POST /api/concepts

Sends slide text to the LLM and extracts key learning concepts.
"""

from fastapi import APIRouter

from backend.models.schemas import ConceptRequest
from backend.services.llm_client import complete_json
from backend.services.parser import slides_to_text
from backend.store import get_session, update_session

router = APIRouter(prefix="/api", tags=["concepts"])


@router.post("/concepts")
def extract_concepts(req: ConceptRequest):
    """
    Extract 5–10 key concepts from the session's slides using the LLM.

    Concepts include a title, student-friendly description,
    importance rating, and the slide numbers they appear on.
    """
    session = get_session(req.session_id)
    slides_text = slides_to_text(session["slides"])

    prompt = f"""You are an expert educator reviewing lecture slides.

SLIDES:
{slides_text}

Task: Extract the 5–10 most important learning concepts from these slides.

Return a JSON array only — no markdown fences, no explanation outside the JSON:
[
  {{
    "id": 1,
    "title": "Short concept title",
    "description": "2–3 sentence explanation a student would understand",
    "importance": "high",
    "slide_refs": [1, 2]
  }}
]

Rules:
- importance must be "high", "medium", or "low"
- slide_refs lists the slide numbers where this concept appears
- Descriptions must be self-contained and student-friendly
"""

    concepts = complete_json(prompt, max_tokens=2048, label="concepts")
    update_session(req.session_id, concepts=concepts)

    return {"session_id": req.session_id, "concepts": concepts}
