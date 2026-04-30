"""
Slide parsing service.

Extracts per-slide text from PDF and PPTX files.
Each slide becomes {"slide_number": int, "text": str}.
"""

import io

from fastapi import HTTPException


def parse_pdf(data: bytes) -> list[dict]:
    """Extract text from every page of a PDF."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise HTTPException(500, "PyMuPDF not installed. Run: pip install pymupdf")

    doc = fitz.open(stream=data, filetype="pdf")
    slides = []
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if text:
            slides.append({"slide_number": i + 1, "text": text})
    return slides


def parse_pptx(data: bytes) -> list[dict]:
    """Extract text from every slide in a PPTX file."""
    try:
        from pptx import Presentation
    except ImportError:
        raise HTTPException(500, "python-pptx not installed. Run: pip install python-pptx")

    prs = Presentation(io.BytesIO(data))
    slides = []
    for i, slide in enumerate(prs.slides):
        parts = [
            shape.text.strip()
            for shape in slide.shapes
            if hasattr(shape, "text") and shape.text.strip()
        ]
        if parts:
            slides.append({"slide_number": i + 1, "text": "\n".join(parts)})
    return slides


def parse_file(filename: str, data: bytes) -> list[dict]:
    """Dispatch to the correct parser based on file extension."""
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext == "pdf":
        return parse_pdf(data)
    elif ext in {"ppt", "pptx"}:
        return parse_pptx(data)
    else:
        raise HTTPException(400, f"Unsupported file type: .{ext}. Use PDF or PPTX.")


def slides_to_text(slides, max_chars_per_slide=500, max_total_chars=6000):
    """
    Format slides into a single string for LLM prompts.

    Truncates per-slide text and stops adding slides once the total
    character budget is reached — keeps prompts within model limits
    regardless of how large the uploaded file is.
    """
    parts = []
    total = 0
    for s in slides:
        text = s["text"][:max_chars_per_slide]
        if total + len(text) > max_total_chars:
            parts.append(f"[... {len(slides) - len(parts)} more slides truncated]")
            break
        parts.append(f"[Slide {s['slide_number']}]\n{text}")
        total += len(text)
    return "\n\n---\n\n".join(parts)