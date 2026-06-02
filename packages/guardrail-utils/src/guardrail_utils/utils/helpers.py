from __future__ import annotations

import re
from hashlib import sha256


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def estimate_tokens(text: str) -> int:
    return max(1, len(text or "") // 4)


def stable_hash(text: str) -> str:
    return sha256((text or "").encode("utf-8")).hexdigest()[:16]


def clamp_score(value: float) -> float:
    return max(0.0, min(1.0, value))
