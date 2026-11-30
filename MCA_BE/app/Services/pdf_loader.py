import re
from pathlib import Path

from pypdf import PdfReader


def _clean_text(text: str) -> str:
    """Tidy up text extracted from a PDF page."""
    # Join words split by a hyphen at the end of a line: "assess-\nment" -> "assessment"
    text = re.sub(r"-\n(?=[a-z])", "", text)
    # Turn single line breaks into spaces but keep blank-line paragraph breaks
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    # Collapse repeated spaces/tabs
    text = re.sub(r"[ \t]+", " ", text)
    # Collapse 3+ line breaks into one paragraph break
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_pdf(path: str) -> list[dict]:
    """
    Extract text from a PDF, page by page.

    Returns a list like:
        [{"page": 1, "text": "..."}, {"page": 2, "text": "..."}]

    Pages with no text (blank or scanned images) are skipped.
    """
    pdf_path = Path(path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    reader = PdfReader(str(pdf_path))

    if reader.is_encrypted:
        # Many PDFs are "encrypted" with an empty password; try that first
        if reader.decrypt("") == 0:
            raise ValueError("PDF is password protected")

    pages = []
    for number, page in enumerate(reader.pages, start=1):
        try:
            raw = page.extract_text() or ""
        except Exception:
            continue  # skip a page that cannot be read instead of failing the whole file

        text = _clean_text(raw)
        if text:
            pages.append({"page": number, "text": text})

    return pages