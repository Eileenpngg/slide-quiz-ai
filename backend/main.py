"""
SlideQuiz AI — FastAPI entry point.

This file only wires things together.
Business logic lives in routers/ and services/.
"""

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from backend.routers import concepts, quiz, upload  # noqa: E402

app = FastAPI(
    title="SlideQuiz AI",
    description="Convert lecture slides into key concepts and interactive quizzes.",
    version="1.0.0",
)

# Allow the React dev server (port 5173) to call the API (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(concepts.router)
app.include_router(quiz.router)


@app.get("/api/health", tags=["meta"])
def health():
    from backend.services.llm_client import MODEL
    return {"status": "ok", "model": MODEL}
