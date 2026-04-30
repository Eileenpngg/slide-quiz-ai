"""
Quiz router

POST /api/quiz/generate  — generate questions from extracted concepts
POST /api/quiz/check     — score a student's submitted answers
GET  /api/session/{id}   — return full session state (debug / resume)
"""

import json

from fastapi import APIRouter, HTTPException

from backend.models.schemas import AnswerSubmission, QuizRequest
from backend.services.llm_client import complete_json
from backend.store import get_session, update_session

router = APIRouter(prefix="/api", tags=["quiz"])


@router.post("/quiz/generate")
def generate_quiz(req: QuizRequest):
    """
    Generate MCQ and True/False questions from the session's concepts.

    Returns the full question list including correct answers —
    the frontend decides what to show based on student vs teacher mode.
    """
    session = get_session(req.session_id)
    if not session.get("concepts"):
        raise HTTPException(400, "Extract concepts before generating a quiz.")

    concepts_json = json.dumps(session["concepts"], indent=2)

    prompt = f"""You are an expert quiz designer for higher education.

KEY CONCEPTS:
{concepts_json}

Task: Generate exactly {req.num_questions} quiz questions covering these concepts.
Use a mix of Multiple Choice (MCQ) and True/False questions.

Return a JSON array only — no markdown, no extra text:
[
  {{
    "id": 1,
    "type": "mcq",
    "question": "Question text ending with a question mark?",
    "options": ["A) First option", "B) Second option", "C) Third option", "D) Fourth option"],
    "correct_answer": "A",
    "explanation": "Why this answer is correct.",
    "concept_id": 1
  }},
  {{
    "id": 2,
    "type": "true_false",
    "question": "A clear statement that is either true or false.",
    "options": ["True", "False"],
    "correct_answer": "True",
    "explanation": "Brief explanation.",
    "concept_id": 2
  }}
]

Rules:
- MCQ correct_answer must be exactly "A", "B", "C", or "D"
- True/False correct_answer must be exactly "True" or "False"
- concept_id must match an id from the concepts list
- Questions must test understanding, not just recall
- MCQ distractors should be plausible but clearly incorrect
"""

    questions = complete_json(prompt, max_tokens=3000, label="quiz questions")
    update_session(req.session_id, quiz=questions)

    return {"session_id": req.session_id, "questions": questions}


@router.post("/quiz/check")
def check_answers(submission: AnswerSubmission):
    """
    Compare a student's answers to the answer key.

    Returns score, percentage, and per-question feedback with explanations.
    """
    session = get_session(submission.session_id)
    if not session.get("quiz"):
        raise HTTPException(404, "No quiz found. Generate a quiz first.")

    results = []
    score = 0

    for q in session["quiz"]:
        user_ans = submission.answers.get(str(q["id"]))
        is_correct = user_ans == q["correct_answer"]
        if is_correct:
            score += 1
        results.append({
            "question_id": q["id"],
            "question": q["question"],
            "type": q["type"],
            "options": q["options"],
            "user_answer": user_ans,
            "correct_answer": q["correct_answer"],
            "is_correct": is_correct,
            "explanation": q["explanation"],
        })

    total = len(session["quiz"])
    return {
        "session_id": submission.session_id,
        "score": score,
        "total": total,
        "percentage": round(score / total * 100) if total else 0,
        "results": results,
    }


@router.get("/session/{session_id}")
def get_session_state(session_id: str):
    """Return the full session (useful for debugging and state recovery)."""
    return get_session(session_id)
