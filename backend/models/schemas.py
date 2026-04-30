"""
Pydantic request/response schemas.
All API contracts live here — single source of truth.
"""

from pydantic import BaseModel, Field


class ConceptRequest(BaseModel):
    session_id: str


class QuizRequest(BaseModel):
    session_id: str
    num_questions: int = Field(default=5, ge=3, le=20)


class AnswerSubmission(BaseModel):
    session_id: str
    answers: dict[str, str]  # {"1": "A", "2": "True", ...}
