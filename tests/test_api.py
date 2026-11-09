import io

import pytest
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def make_pptx_bytes(texts=("Intro to Python", "Variables and Types")) -> bytes:
    from pptx import Presentation
    from pptx.util import Inches

    # Builds and save pptx slide and return raw bytes
    prs = Presentation()
    blank = prs.slide_layouts[6]
    for text in texts:
        slide = prs.slides.add_slide(blank)
        tb = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(2))
        tb.text_frame.text = text
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


def test_health_check():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_upload_pptx_returns_session():
    data = make_pptx_bytes()
    resp = client.post(
        "/api/upload",
        files={"file": ("lecture.pptx", data, "application/vnd.openxmlformats-officedocument.presentationml.presentation")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "session_id" in body
    assert body["slide_count"] == 2
    assert body["filename"] == "lecture.pptx"


def test_upload_unsupported_type_returns_400():
    resp = client.post(
        "/api/upload",
        files={"file": ("notes.txt", b"some text", "text/plain")},
    )
    assert resp.status_code == 400


def test_concepts_missing_session_returns_404():
    resp = client.post("/api/concepts", json={"session_id": "does-not-exist"})
    assert resp.status_code == 404


def test_quiz_check_scores_correctly():
    data = make_pptx_bytes()
    upload_resp = client.post(
        "/api/upload",
        files={"file": ("lecture.pptx", data, "application/vnd.openxmlformats-officedocument.presentationml.presentation")},
    )
    session_id = upload_resp.json()["session_id"]

    from backend import store
    store.update_session(session_id, quiz=[
        {
            "id": 1,
            "type": "mcq",
            "question": "What is 2 + 2?",
            "options": ["A) 3", "B) 4", "C) 5", "D) 6"],
            "correct_answer": "B",
            "explanation": "Basic arithmetic.",
            "concept_id": 1,
        },
        {
            "id": 2,
            "type": "true_false",
            "question": "Python is a programming language.",
            "options": ["True", "False"],
            "correct_answer": "True",
            "explanation": "Yes, Python is a programming language.",
            "concept_id": 1,
        },
    ])

    resp = client.post(
        "/api/quiz/check",
        json={"session_id": session_id, "answers": {"1": "B", "2": "True"}},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["score"] == 2
    assert body["total"] == 2
    assert body["percentage"] == 100


def test_quiz_check_partial_score():
    data = make_pptx_bytes()
    upload_resp = client.post(
        "/api/upload",
        files={"file": ("lecture.pptx", data, "application/vnd.openxmlformats-officedocument.presentationml.presentation")},
    )
    session_id = upload_resp.json()["session_id"]

    from backend import store
    store.update_session(session_id, quiz=[
        {
            "id": 1,
            "type": "mcq",
            "question": "What is 2 + 2?",
            "options": ["A) 3", "B) 4", "C) 5", "D) 6"],
            "correct_answer": "B",
            "explanation": "Basic arithmetic.",
            "concept_id": 1,
        },
    ])

    resp = client.post(
        "/api/quiz/check",
        json={"session_id": session_id, "answers": {"1": "A"}},
    )
    body = resp.json()
    assert body["score"] == 0
    assert body["percentage"] == 0
    assert body["results"][0]["is_correct"] is False
