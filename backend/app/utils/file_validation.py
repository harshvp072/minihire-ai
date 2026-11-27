"""
PDF file validation utilities.
Separates validation logic from route handlers.
"""
from app.core.security import validate_pdf_upload


def validate_pdf(content: bytes, filename: str) -> None:
    """
    Validate a PDF upload.
    Raises ValueError with a user-facing message on failure.
    """
    validate_pdf_upload(content, filename)
