import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.API.Deps import require_role
from app.db.database import db
from app.Services.syllabus_indexer import index_pdf_file
from app.Services.vector_store import delete_subject

router = APIRouter(prefix="/upload", tags=["upload"])

# backend/app/api/routes_upload.py -> parents[2] is the backend/ folder
SYLLABUS_DIR = Path(__file__).resolve().parents[2] / "data" / "syllabus_pdfs"

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


def _clean_name(text: str) -> str:
    """Make a safe file name: 'Data Structures!' -> 'Data_Structures'."""
    text = re.sub(r"[^A-Za-z0-9 _-]", "", text).strip()
    return re.sub(r"\s+", "_", text)


@router.post("")
async def upload_syllabus(
    semester: str = Form(...),          # e.g. "sem1"
    subject: str = Form(...),           # e.g. "Data Structures"
    file: UploadFile = File(...),
    user=Depends(require_role("faculty")),
):
    """Faculty only: upload a syllabus PDF and index it for the chatbot."""
    # 1. Validate input
    if not re.fullmatch(r"sem\d+", semester):
        raise HTTPException(400, "Semester must look like sem1, sem2, sem3...")

    safe_subject = _clean_name(subject)
    if not safe_subject:
        raise HTTPException(400, "Invalid subject name")

    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(413, "File too large (max 20 MB)")
    if not content.startswith(b"%PDF"):
        raise HTTPException(400, "File is not a valid PDF")

    # 2. Save the PDF to data/syllabus_pdfs/<semester>/<subject>.pdf
    folder = SYLLABUS_DIR / semester
    folder.mkdir(parents=True, exist_ok=True)
    pdf_path = folder / f"{safe_subject}.pdf"

    replacing = pdf_path.exists()
    if replacing:
        # Remove old vectors so the subject is not indexed twice
        await run_in_threadpool(delete_subject, semester, safe_subject.replace("_", " "))

    pdf_path.write_bytes(content)

    # 3. Index it (extract -> chunk -> embed -> store)
    try:
        chunk_count = await run_in_threadpool(
            index_pdf_file, pdf_path, semester, safe_subject.replace("_", " ")
        )
    except Exception as e:
        pdf_path.unlink(missing_ok=True)   # don't keep a PDF that failed to index
        raise HTTPException(500, f"Failed to process PDF: {e}")

    # 4. Save metadata in MongoDB
    await db.syllabus_files.update_one(
        {"semester": semester, "subject": safe_subject},
        {"$set": {
            "semester": semester,
            "subject": safe_subject,
            "filename": pdf_path.name,
            "chunks": chunk_count,
            "uploaded_by": user["email"],
            "uploaded_at": datetime.now(timezone.utc),
        }},
        upsert=True,
    )

    return {
        "message": "Syllabus replaced and indexed" if replacing else "Syllabus uploaded and indexed",
        "semester": semester,
        "subject": safe_subject.replace("_", " "),
        "chunks": chunk_count,
    }


@router.delete("/{semester}/{subject}")
async def delete_syllabus(
    semester: str,
    subject: str,
    user=Depends(require_role("faculty")),
):
    """Faculty only: delete a syllabus PDF and its vectors."""
    if not re.fullmatch(r"sem\d+", semester):
        raise HTTPException(400, "Invalid semester")

    safe_subject = _clean_name(subject)
    pdf_path = SYLLABUS_DIR / semester / f"{safe_subject}.pdf"
    if not safe_subject or not pdf_path.exists():
        raise HTTPException(404, "Syllabus not found")

    await run_in_threadpool(delete_subject, semester, safe_subject.replace("_", " "))
    pdf_path.unlink()
    await db.syllabus_files.delete_one({"semester": semester, "subject": safe_subject})

    # Remove the semester folder if it is now empty
    folder = SYLLABUS_DIR / semester
    if folder.exists() and not any(folder.iterdir()):
        shutil.rmtree(folder)

    return {"message": f"Deleted {safe_subject.replace('_', ' ')} from {semester}"}