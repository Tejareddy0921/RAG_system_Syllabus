import hashlib
import math
import re

EMBEDDING_DIM = 384


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _embed(text: str) -> list[float]:
    """Create a deterministic hashed bag-of-words vector locally."""
    vector = [0.0] * EMBEDDING_DIM
    counts: dict[str, int] = {}
    for token in _tokenize(text):
        counts[token] = counts.get(token, 0) + 1

    for token, count in counts.items():
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "little") % EMBEDDING_DIM
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign * count

    norm = math.sqrt(sum(value * value for value in vector))
    if norm:
        vector = [value / norm for value in vector]
    return vector


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    return [_embed(text) for text in texts]


def embed_query(text: str) -> list[float]:
    return _embed(text)