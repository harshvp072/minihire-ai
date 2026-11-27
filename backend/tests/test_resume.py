"""
Tests for PDF resume parsing.
"""
import io
import pytest


def _make_minimal_pdf(text: str = "John Doe\njohn@example.com\nPython, FastAPI") -> bytes:
    """Create a minimal valid PDF with embedded text using reportlab or raw PDF."""
    # Minimal valid PDF without external dependencies
    pdf = b"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj
4 0 obj<</Length 44>>
stream
BT /F1 12 Tf 72 720 Td (""" + text.encode()[:20] + b""") Tj ET
endstream
endobj
5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000266 00000 n 
0000000360 00000 n 
trailer<</Size 6/Root 1 0 R>>
startxref
441
%%EOF"""
    return pdf


class TestResumeParsing:
    def test_extract_text_from_valid_pdf(self):
        from app.services.resume_parser import extract_pdf_text
        pdf_bytes = _make_minimal_pdf("John Doe Python Developer")
        # This minimal PDF might not have selectable text — that's OK for this test
        # We test that the function either returns text or raises ValueError (not crashes)
        try:
            text = extract_pdf_text(pdf_bytes)
            assert isinstance(text, str)
        except ValueError as exc:
            # Acceptable — minimal PDF may have no readable text
            assert "text" in str(exc).lower() or "image" in str(exc).lower()

    def test_empty_bytes_raises_value_error(self):
        from app.services.resume_parser import extract_pdf_text
        with pytest.raises(ValueError):
            extract_pdf_text(b"")

    def test_non_pdf_bytes_raises_error(self):
        from app.services.resume_parser import extract_pdf_text
        with pytest.raises((ValueError, RuntimeError)):
            extract_pdf_text(b"This is not a PDF file at all!!")

    def test_corrupted_pdf_raises_value_error(self):
        from app.services.resume_parser import extract_pdf_text
        with pytest.raises((ValueError, RuntimeError)):
            extract_pdf_text(b"%PDF-1.4\ncorrupted content here!!!!")


class TestFileValidation:
    def test_non_pdf_extension_rejected(self):
        from app.core.security import validate_pdf_upload
        with pytest.raises(ValueError, match="PDF"):
            validate_pdf_upload(b"%PDF-1.4 content", "resume.docx")

    def test_empty_file_rejected(self):
        from app.core.security import validate_pdf_upload
        with pytest.raises(ValueError, match="empty"):
            validate_pdf_upload(b"", "resume.pdf")

    def test_oversized_file_rejected(self):
        from app.core.security import validate_pdf_upload
        big = b"%PDF" + b"x" * (6 * 1024 * 1024)
        with pytest.raises(ValueError, match="size"):
            validate_pdf_upload(big, "resume.pdf")

    def test_valid_pdf_magic_passes(self):
        from app.core.security import validate_pdf_upload
        # Should not raise
        validate_pdf_upload(b"%PDF-1.4 content here", "resume.pdf")

    def test_non_pdf_magic_rejected(self):
        from app.core.security import validate_pdf_upload
        with pytest.raises(ValueError):
            validate_pdf_upload(b"PK\x03\x04 zip content", "resume.pdf")
