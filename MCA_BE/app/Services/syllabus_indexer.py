import logging
import re
import threading
from pathlib import Path

from app.Services.chunker import chunk_pages
from app.Services.embedder import embed_texts
from app.Services.pdf_loader import load_pdf
from app.Services.vector_store import prune_sources, replace_source, source_mtimes

logger = logging.getLogger(__name__)
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
_SEMESTER_PATTERN = re.compile(r"(?:sem|sam)(\d+)", re.IGNORECASE)
_sync_lock = threading.RLock()
_failed_mtimes: dict[str, int] = {}


def _source_details(pdf_path: Path) -> tuple[str, str, str]:
    relative_path = pdf_path.relative_to(DATA_DIR)
    source_path = relative_path.as_posix()
    semester = "all"

    for part in relative_path.parts[:-1]:
        match = _SEMESTER_PATTERN.fullmatch(part)
        if match:
            semester = f"sem{int(match.group(1))}"
            break

    parent_name = pdf_path.parent.name
    if _SEMESTER_PATTERN.fullmatch(parent_name) or parent_name.lower() == "syllabus_pdfs":
        subject = pdf_path.stem.replace("_", " ").strip()
    else:
        subject = parent_name.replace("_", " ").strip()

    return source_path, semester, subject or pdf_path.stem


def index_pdf_file(pdf_path: Path, semester: str, subject: str) -> int:
    """Extract, chunk, and index one PDF, replacing its previously indexed content."""
    pdf_path = pdf_path.resolve()
    source_path = pdf_path.relative_to(DATA_DIR).as_posix()
    pages = load_pdf(str(pdf_path))
    chunks = chunk_pages(pages)
    if not chunks:
        raise ValueError("No readable text found in this PDF (is it a scanned image?)")

    vectors = embed_texts([chunk["text"] for chunk in chunks])
    modified_ns = pdf_path.stat().st_mtime_ns
    metadata = [
        {
            "text": chunk["text"],
            "page": chunk["page"],
            "subject": subject,
            "semester": semester,
            "source_path": source_path,
            "source_mtime_ns": modified_ns,
        }
        for chunk in chunks
    ]
    replace_source(source_path, vectors, metadata)
    return len(chunks)


def sync_data_directory() -> None:
    """Index new or changed PDFs under data/ and remove chunks for deleted files."""
    if not DATA_DIR.exists():
        return

    with _sync_lock:
        pdf_paths = sorted(path for path in DATA_DIR.rglob("*.pdf") if path.is_file())
        valid_sources = {path.relative_to(DATA_DIR).as_posix() for path in pdf_paths}
        indexed_mtimes = source_mtimes()

        for pdf_path in pdf_paths:
            source_path, semester, subject = _source_details(pdf_path)
            modified_ns: int | None = None
            try:
                modified_ns = pdf_path.stat().st_mtime_ns
                if (
                    indexed_mtimes.get(source_path) == modified_ns
                    or _failed_mtimes.get(source_path) == modified_ns
                ):
                    continue
                index_pdf_file(pdf_path, semester, subject)
                _failed_mtimes.pop(source_path, None)
                logger.info("Indexed syllabus PDF %s (%s, %s)", source_path, semester, subject)
            except Exception as error:
                if modified_ns is not None:
                    _failed_mtimes[source_path] = modified_ns
                logger.error("Could not index syllabus PDF %s: %s", source_path, error)

        for stale_source in _failed_mtimes.keys() - valid_sources:
            del _failed_mtimes[stale_source]
        prune_sources(valid_sources)
