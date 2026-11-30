import re

CHUNK_SIZE = 800      # max characters per chunk
CHUNK_OVERLAP = 150   # characters repeated between neighbouring chunks
MIN_CHUNK_LENGTH = 20  # ignore tiny leftovers (page numbers, stray headings)


def _split_units(text: str) -> list[str]:
    """Split text into sentence-sized pieces (breaking at line breaks and . ! ?)."""
    units = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [u.strip() for u in units if u.strip()]


def _hard_split(unit: str, size: int, overlap: int) -> list[str]:
    """Cut one very long piece (e.g. a huge table row) into fixed-size parts."""
    step = max(size - overlap, 1)
    return [unit[i:i + size] for i in range(0, len(unit), step)]


def chunk_pages(
    pages: list[dict],
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    """
    Split page texts into overlapping chunks.

    Input:   [{"page": 1, "text": "..."}, ...]          (from pdf_loader.load_pdf)
    Output:  [{"text": "...", "page": 1}, ...]

    Chunks never cross a page boundary, so every chunk has an exact page number
    for the source cards. Chunks break at sentence ends where possible.
    """
    if overlap >= chunk_size:
        overlap = chunk_size // 4

    chunks: list[dict] = []

    for page in pages:
        # Break the page into sentences, and cut any oversized sentence
        units: list[str] = []
        for unit in _split_units(page["text"]):
            if len(unit) > chunk_size:
                units.extend(_hard_split(unit, chunk_size, overlap))
            else:
                units.append(unit)

        current: list[str] = []
        current_len = 0

        for unit in units:
            if current and current_len + len(unit) + 1 > chunk_size:
                # Current chunk is full: save it
                text = " ".join(current).strip()
                if len(text) >= MIN_CHUNK_LENGTH:
                    chunks.append({"text": text, "page": page["page"]})

                # Start the next chunk with the last few sentences (the overlap)
                carry: list[str] = []
                carry_len = 0
                for u in reversed(current):
                    if carry_len + len(u) + 1 > overlap:
                        break
                    carry.insert(0, u)
                    carry_len += len(u) + 1
                current, current_len = carry, carry_len

            current.append(unit)
            current_len += len(unit) + 1

        # Save the last chunk of the page
        if current:
            text = " ".join(current).strip()
            if len(text) >= MIN_CHUNK_LENGTH:
                chunks.append({"text": text, "page": page["page"]})

    return chunks