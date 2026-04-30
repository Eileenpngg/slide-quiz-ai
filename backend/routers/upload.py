"""
Upload router — POST /api/upload

Accepts a PDF or PPTX file, extracts slide text, creates a session.
"""

import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.services.parser import parse_file
from backend.store import create_session

router = APIRouter(prefix="/api", tags=["upload"])


@router.post("/upload")
async def upload_slides(file: UploadFile = File(...)):
    """
    Upload a PDF or PPTX file.

    Returns the session_id used in all subsequent requests,
    plus the number of slides successfully extracted.
    """
    filename = file.filename or ""
    data = await file.read()

    slides = parse_file(filename, data)

    if not slides:
        raise HTTPException(422, "No readable text was found in the uploaded file.")

    session_id = str(uuid.uuid4())
    create_session(session_id, {
        "filename": filename,
        "slides": slides,
        "concepts": None,
        "quiz": None,
    })

    return {
        "session_id": session_id,
        "filename": filename,
        "slide_count": len(slides),
    }
