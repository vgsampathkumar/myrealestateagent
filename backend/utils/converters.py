"""Conversion utilities (e.g., sqft to acres)."""

SQFT_PER_ACRE = 43560.0


def sqft_to_acres(sqft: float) -> float:
    return float(sqft) / SQFT_PER_ACRE
