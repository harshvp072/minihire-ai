"""
Security utilities: file validation, CORS helpers, rate-limit stubs.
"""
import hashlib
from pathlib import Path

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# PDF magic bytes (first 4 bytes of every standard PDF)
_PDF_MAGIC = b"%PDF"
# Some PDFs start with a BOM or whitespace; also accept first 1024 bytes
_PDF_MAGIC_RELAXED = b"%PDF"


def validate_pdf_upload(content: bytes, filename: str) -> None:
    """
    Raise ValueError with a user-facing message if the upload is invalid.

    Checks:
    - File extension is .pdf
    - File size within limit
    - File is not empty
    - Magic bytes match PDF signature
    """
    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are accepted.")

    if len(content) == 0:
        raise ValueError("The uploaded file is empty.")

    if len(content) > settings.max_upload_size_bytes:
        raise ValueError(
            f"File exceeds the {settings.max_upload_size_mb} MB size limit."
        )

    if not content.startswith(_PDF_MAGIC) and b"%PDF" not in content[:1024]:
        raise ValueError(
            "The file does not appear to be a valid PDF. "
            "Please upload an unencrypted, text-based PDF."
        )


def safe_filename(filename: str) -> str:
    """
    Return a sanitized filename with only the basename and no path traversal.
    """
    return Path(filename).name


def file_hash(content: bytes) -> str:
    """Return SHA-256 hex digest of file content (used for deduplication)."""
    return hashlib.sha256(content).hexdigest()
