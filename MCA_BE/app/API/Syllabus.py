import re
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from app.API.Deps import get_current_user

router = APIRouter(prefix="/syllabus", tags=["syllabus"])

# backend/app/api/routes_syllabus.py -> parents[2] is the backend/ folder
SYLLABUS_DIR = Path(__file__).resolve().parents[2] / "data" / "syllabus_pdfs"
DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def _semester_sort_key(name: str) -> int:
    """Sort sem1, sem2, ..., sem10 numerically instead of alphabetically."""
    match = re.search(r"\d+", name)
    return int(match.group()) if match else 0


def _list_semesters() -> list[str]:
    folders = set()
    if SYLLABUS_DIR.exists():
        folders.update(p.name for p in SYLLABUS_DIR.iterdir() if p.is_dir())

    if DATA_DIR.exists():
        for path in DATA_DIR.iterdir():
            if not path.is_dir():
                continue
            match = re.fullmatch(r"(?:sem|sam)(\d+)", path.name, re.IGNORECASE)
            if match:
                folders.add(f"sem{int(match.group(1))}")

    return sorted(folders, key=_semester_sort_key)


def _list_subjects(semester: str) -> list[dict]:
    expected_semester = semester.lower()
    subjects = []
    if not DATA_DIR.exists():
        return subjects

    for pdf in sorted(DATA_DIR.rglob("*.pdf")):
        relative_path = pdf.relative_to(DATA_DIR)
        path_semester = None
        for part in relative_path.parts[:-1]:
            match = re.fullmatch(r"(?:sem|sam)(\d+)", part, re.IGNORECASE)
            if match:
                path_semester = f"sem{int(match.group(1))}"
                break

        if path_semester != expected_semester:
            continue

        managed = pdf.is_relative_to(SYLLABUS_DIR)
        parent_name = pdf.parent.name
        if re.fullmatch(r"(?:sem|sam)\d+", parent_name, re.IGNORECASE):
            subject = pdf.stem.replace("_", " ").strip()
        else:
            subject = parent_name.replace("_", " ").strip()

        subjects.append({
            "subject": subject or pdf.stem,
            "file": pdf.name,
            "managed": managed,
        })
    return subjects


@router.get("/semesters")
async def get_semesters(user=Depends(get_current_user)):
    """List all semesters that have a syllabus folder, e.g. ['sem1', 'sem2']."""
    return {"semesters": _list_semesters()}


@router.get("/semesters/{semester}/subjects")
async def get_subjects(semester: str, user=Depends(get_current_user)):
    """List the subjects (PDF files) uploaded for one semester."""
    # Only accept names that really exist, which also blocks path tricks like ../
    if semester not in _list_semesters():
        raise HTTPException(404, f"Semester '{semester}' not found")
    return {"semester": semester, "subjects": _list_subjects(semester)}


@router.get("/subjects")
async def get_all_subjects(user=Depends(get_current_user)):
    """List every semester with its subjects in one response."""
    data = []
    for sem in _list_semesters():
        subjects = _list_subjects(sem)
        data.append({
            "semester": sem,
            "count": len(subjects),
            "subjects": subjects,
        })
    return {"syllabus": data}