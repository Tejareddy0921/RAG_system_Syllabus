import json
import threading
from pathlib import Path
from typing import Optional

import faiss
import numpy as np

from app.Services.embedder import EMBEDDING_DIM

# backend/app/services/vector_store.py -> parents[2] is the backend/ folder
INDEX_DIR = Path(__file__).resolve().parents[2] / "data" / "vector_index"
INDEX_FILE = INDEX_DIR / "index.faiss"
META_FILE = INDEX_DIR / "metadata.json"

_lock = threading.Lock()
_index: Optional[faiss.Index] = None
_metadata: list[dict] = []   # _metadata[i] describes vector number i in the index


def _new_index() -> faiss.Index:
    # Inner product on normalized vectors == cosine similarity
    return faiss.IndexFlatIP(EMBEDDING_DIM)


def _load() -> None:
    """Load the index from disk the first time it is needed."""
    global _index, _metadata
    if _index is not None:
        return

    if INDEX_FILE.exists() and META_FILE.exists():
        _index = faiss.read_index(str(INDEX_FILE))
        _metadata = json.loads(META_FILE.read_text(encoding="utf-8"))
    else:
        _index = _new_index()
        _metadata = []


def _save() -> None:
    """Write the index and its metadata to data/vector_index/."""
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(_index, str(INDEX_FILE))
    META_FILE.write_text(json.dumps(_metadata, ensure_ascii=False), encoding="utf-8")


def add_chunks(vectors: list[list[float]], metadata: list[dict]) -> None:
    """
    Add chunk vectors to the index.
    metadata[i] must hold: text, page, subject, semester  (for vectors[i]).
    """
    if len(vectors) != len(metadata):
        raise ValueError("vectors and metadata must have the same length")
    if not vectors:
        return

    array = np.array(vectors, dtype="float32")

    with _lock:
        _load()
        _index.add(array)
        _metadata.extend(metadata)
        _save()


def source_mtimes() -> dict[str, int]:
    """Return the indexed modification time for each file-backed source."""
    with _lock:
        _load()
        return {
            meta["source_path"]: meta["source_mtime_ns"]
            for meta in _metadata
            if "source_path" in meta and "source_mtime_ns" in meta
        }


def _keep_metadata(keep: list[int]) -> None:
    """Rebuild the flat index with only the metadata entries at the given positions."""
    global _index, _metadata

    new_index = _new_index()
    if keep:
        all_vectors = _index.reconstruct_n(0, _index.ntotal)
        new_index.add(all_vectors[keep])

    _index = new_index
    _metadata = [_metadata[i] for i in keep]


def replace_source(
    source_path: str,
    vectors: list[list[float]],
    metadata: list[dict],
) -> None:
    """Replace all indexed chunks belonging to one PDF source."""
    if len(vectors) != len(metadata):
        raise ValueError("vectors and metadata must have the same length")
    if not vectors:
        raise ValueError("A source must contain at least one indexed chunk")

    array = np.array(vectors, dtype="float32")

    with _lock:
        _load()
        keep = [
            i for i, meta in enumerate(_metadata)
            if meta.get("source_path") != source_path
        ]
        if len(keep) != len(_metadata):
            _keep_metadata(keep)

        _index.add(array)
        _metadata.extend(metadata)
        _save()


def prune_sources(valid_sources: set[str]) -> None:
    """Remove file-backed chunks for PDFs that no longer exist."""
    with _lock:
        _load()
        keep = [
            i for i, meta in enumerate(_metadata)
            if "source_path" not in meta or meta["source_path"] in valid_sources
        ]
        if len(keep) == len(_metadata):
            return

        _keep_metadata(keep)
        _save()


def search(
    query_vector: list[float],
    k: int = 5,
    semester: Optional[str] = None,
) -> list[dict]:
    """
    Return the k most similar chunks, optionally only from one semester.
    Each result: {"text", "page", "subject", "semester", "score"}.
    """
    query = np.array([query_vector], dtype="float32")

    with _lock:
        _load()
        total = _index.ntotal
        if total == 0:
            return []

        # With a semester filter, search everything and filter afterwards.
        # A syllabus index is small, so this is fast and keeps results correct.
        n = total if semester else min(k, total)
        scores, ids = _index.search(query, n)

        results = []
        for score, idx in zip(scores[0], ids[0]):
            if idx == -1:
                continue
            meta = _metadata[idx]
            if semester and meta.get("semester") != semester:
                continue
            results.append({**meta, "score": float(score)})
            if len(results) == k:
                break

    return results


def delete_subject(semester: str, subject: str) -> None:
    """Remove all chunks of one subject (used on re-upload and delete)."""
    global _index, _metadata

    with _lock:
        _load()

        keep = [
            i for i, m in enumerate(_metadata)
            if not (
                m.get("semester") == semester
                and m.get("subject", "").lower() == subject.lower()
            )
        ]
        if len(keep) == len(_metadata):
            return  # nothing to delete

        # FAISS flat indexes cannot remove items, so rebuild with the ones we keep.
        _keep_metadata(keep)
        _save()