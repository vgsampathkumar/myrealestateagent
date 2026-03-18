"""Filter implementations: East-facing detection and lot size normalization."""
import re
from typing import Tuple, Optional

POSITIVE_PATTERNS = [
    r"\beast-facing\b",
    r"\beast facing\b",
    r"\bfaces?\s+east\b",
    r"\bfacing\s+east\b",
    r"\beastern\s+exposure\b",
    r"\bfaces\s+e\b",
]
NEGATIVE_PATTERNS = [r"\bnot\s+east(?:-?facing)?\b", r"\beastwood\b"]

POS_RE = re.compile("(" + "|".join(POSITIVE_PATTERNS) + ")", re.IGNORECASE)
NEG_RE = re.compile("(" + "|".join(NEGATIVE_PATTERNS) + ")", re.IGNORECASE)

SQFT_PER_ACRE = 43560.0


def lot_size_to_acres(value: float, unit: str) -> Optional[float]:
    try:
        unit = (unit or "").lower()
        if "sq" in unit:
            return float(value) / SQFT_PER_ACRE
        if "acre" in unit:
            return float(value)
        # fallback assume sqft
        return float(value) / SQFT_PER_ACRE
    except Exception:
        return None


def is_east_facing(description: str = "", orientation: str = None) -> Tuple[bool, float]:
    """Detect east-facing orientation from metadata or description.

    Returns (is_east, confidence)
    """
    if orientation:
        if str(orientation).strip().upper().startswith("E"):
            return True, 0.95
    if NEG_RE.search(description or ""):
        return False, 0.0
    if POS_RE.search(description or ""):
        return True, 0.85
    return False, 0.0
