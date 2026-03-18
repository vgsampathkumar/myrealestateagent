"""Zillow mock API module for local development and tests.

Provides:
- get_mock_listings(location) -> list of listing dicts
- normalize_lot_size(lot) -> dict with acres, rounded, raw, unit
- detect_east_facing(listing) -> (bool, confidence)
"""
import re

SQFT_PER_ACRE = 43560.0

APEX_ZIPS = {"27502", "27523", "27539"}

POSITIVE_PATTERNS = [
    r"\beast-facing\b",
    r"\beast facing\b",
    r"\bfaces?\s+east\b",
    r"\bfacing\s+east\b",
    r"\beastern\s+exposure\b",
    r"\bfront faces east\b",
    r"\bfaces\s+e\b",
]
NEGATIVE_PATTERNS = [
    r"\bnot\s+east(?:-?facing)?\b",
    r"\beastwood\b",
]

POS_RE = re.compile("(" + "|".join(POSITIVE_PATTERNS) + ")", re.IGNORECASE)
NEG_RE = re.compile("(" + "|".join(NEGATIVE_PATTERNS) + ")", re.IGNORECASE)


def sqft_to_acres(value):
    return float(value) / SQFT_PER_ACRE


def normalize_lot_size(lot):
    if not lot:
        return None
    val = lot.get("value")
    unit = (lot.get("unit") or "").lower()
    try:
        if unit.startswith("sq") or unit.startswith("sqft") or unit.startswith("sq ft"):
            acres = sqft_to_acres(float(val))
            return {"acres": acres, "rounded": round(acres, 2), "raw": val, "unit": "sqft"}
        if unit.startswith("acre"):
            acres = float(val)
            return {"acres": acres, "rounded": round(acres, 2), "raw": val, "unit": "acre"}
        # fallback: try to interpret as number of sqft
        valf = float(val)
        acres = sqft_to_acres(valf)
        return {"acres": acres, "rounded": round(acres, 2), "raw": val, "unit": "assumed_sqft"}
    except Exception:
        return None


def detect_east_facing(listing):
    orient = listing.get("orientation")
    if orient:
        if str(orient).strip().upper().startswith("E"):
            return True, 0.95

    desc = listing.get("description") or ""
    if NEG_RE.search(desc):
        return False, 0.0
    if POS_RE.search(desc):
        return True, 0.85

    return False, 0.0


def get_mock_listings(location="Apex"):
    # Return a small set of mocked listings for Apex/Cary and others.
    return [
        {
            "id": "Z-1",
            "address": {"street": "123 Eastview Dr", "city": "Apex", "zip": "27502"},
            "list_price": 450000,
            "lot_size": {"value": 10890, "unit": "sqft"},
            "orientation": None,
            "description": "Beautiful home with an east-facing backyard and morning sun.",
        },
        {
            "id": "Z-2",
            "address": {"street": "7 West St", "city": "Apex", "zip": "27523"},
            "list_price": 375000,
            "lot_size": {"value": 12000, "unit": "sqft"},
            "orientation": "E",
            "description": "Open floorplan. Faces E.",
        },
        {
            "id": "Z-3",
            "address": {"street": "44 Eastwood Ave", "city": "Cary", "zip": "27511"},
            "list_price": 500000,
            "lot_size": {"value": 10889, "unit": "sqft"},
            "orientation": None,
            "description": "Charming rambler near Eastwood Park. Not east-facing.",
        },
        {
            "id": "Z-4",
            "address": {"street": "9 South Rd", "city": "Raleigh", "zip": "27601"},
            "list_price": 300000,
            "lot_size": {"value": 0.3, "unit": "acres"},
            "orientation": None,
            "description": "Lovely home with western exposure.",
        },
        {
            "id": "Z-5",
            "address": {"street": "12 Pine Ln", "city": "Apex", "zip": "27539"},
            "list_price": 410000,
            "lot_size": {"value": 10891, "unit": "sqft"},
            "orientation": None,
            "description": "Faces east with great morning light.",
        },
    ]
