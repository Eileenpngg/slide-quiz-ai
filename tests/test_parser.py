import io

import pytest

from backend.services.parser import parse_file, parse_pptx, slides_to_text


def make_pptx_bytes(texts: list[str]) -> bytes:
    from pptx import Presentation
    from pptx.util import Inches

    prs = Presentation()
    blank = prs.slide_layouts[6]
    for text in texts:
        slide = prs.slides.add_slide(blank)
        tb = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(2))
        tb.text_frame.text = text
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


def test_parse_pptx_extracts_text():
    data = make_pptx_bytes(["Hello World", "Second Slide"])
    slides = parse_pptx(data)
    assert len(slides) == 2
    assert slides[0]["slide_number"] == 1
    assert "Hello World" in slides[0]["text"]
    assert slides[1]["slide_number"] == 2


def test_parse_pptx_skips_empty_slides():
    data = make_pptx_bytes(["Content", "", "More Content"])
    slides = parse_pptx(data)
    assert len(slides) == 2


def test_parse_file_dispatches_pptx():
    data = make_pptx_bytes(["Test content"])
    slides = parse_file("lecture.pptx", data)
    assert len(slides) == 1
    assert "Test content" in slides[0]["text"]


def test_parse_file_unsupported_raises():
    from fastapi import HTTPException

    with pytest.raises(HTTPException) as exc_info:
        parse_file("notes.txt", b"some text")
    assert exc_info.value.status_code == 400


def test_slides_to_text_includes_slide_headers():
    slides = [
        {"slide_number": 1, "text": "Introduction to Python"},
        {"slide_number": 2, "text": "Variables and Types"},
    ]
    result = slides_to_text(slides)
    assert "[Slide 1]" in result
    assert "Introduction to Python" in result
    assert "[Slide 2]" in result


def test_slides_to_text_truncates_at_budget():
    slides = [{"slide_number": i, "text": "x" * 600} for i in range(1, 20)]
    result = slides_to_text(slides, max_chars_per_slide=500, max_total_chars=1000)
    assert "truncated" in result
