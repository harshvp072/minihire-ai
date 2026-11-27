"""
PDF resume text extraction using PyMuPDF (pymupdf / fitz).

Supports PyMuPDF 1.x and 2.x APIs.

Design decisions:
- Each page's text is extracted in layout-preserving mode.
- Pages are joined with double newlines to maintain section separation.
- Encrypted PDFs raise ValueError immediately.
- Image-only pages (no selectable text) are detected and reported.
"""
import io
import logging

logger = logging.getLogger(__name__)


def extract_pdf_text(content: bytes) -> str:
    """
    Extract all text from a PDF supplied as raw bytes.

    Args:
        content: Raw bytes of a PDF file.

    Returns:
        Concatenated text from all pages.

    Raises:
        ValueError: For encrypted, corrupted, or image-only PDFs.
        RuntimeError: For unexpected PyMuPDF errors.
    """
    try:
        import pymupdf  # PyMuPDF 2.x preferred
        _open = pymupdf.open
        _exc_cls = Exception
    except ImportError:
        try:
            import fitz as pymupdf  # type: ignore[no-redef]
            _open = pymupdf.open
            _exc_cls = Exception
        except ImportError as exc:
            raise RuntimeError("PyMuPDF is not installed. Run: pip install pymupdf") from exc

    try:
        doc = _open(stream=content, filetype="pdf")
    except Exception as exc:
        err_msg = str(exc).lower()
        if "password" in err_msg or "encrypted" in err_msg:
            raise ValueError(
                "This PDF is password-protected. Please upload an unencrypted PDF."
            )
        raise ValueError(f"The PDF file appears to be corrupted or invalid: {exc}") from exc

    # Check encryption
    encrypted = getattr(doc, "is_encrypted", False) or getattr(doc, "needs_pass", False)
    if encrypted:
        doc.close()
        raise ValueError(
            "This PDF is password-protected. Please upload an unencrypted PDF."
        )

    page_count = len(doc)
    if page_count == 0:
        doc.close()
        raise ValueError("The PDF contains no pages.")

    pages_text: list[str] = []
    image_only_pages = 0

    for page_num in range(page_count):
        page = doc[page_num]

        # Try to extract text — API compatible with both 1.x and 2.x
        try:
            text = page.get_text("text")  # type: ignore[attr-defined]
        except AttributeError:
            try:
                text = page.getText("text")  # type: ignore[attr-defined]
            except AttributeError:
                text = ""

        if text and text.strip():
            pages_text.append(text.strip())
        else:
            # Check if the page has images but no text (scanned page)
            try:
                image_list = page.get_images(full=False)
            except AttributeError:
                image_list = []
            if image_list:
                image_only_pages += 1
                logger.debug("Page %d appears to be image-only.", page_num + 1)

    doc.close()

    if not pages_text and image_only_pages > 0:
        raise ValueError(
            "This PDF appears to be a scanned document or image-only file. "
            "MiniHire AI requires a text-based PDF resume. "
            "Please export your resume from a word processor or PDF editor."
        )

    if not pages_text:
        raise ValueError("No readable text could be extracted from this PDF.")

    full_text = "\n\n".join(pages_text)
    logger.debug(
        "Extracted %d characters from %d pages (%d image-only).",
        len(full_text),
        page_count,
        image_only_pages,
    )
    return full_text
