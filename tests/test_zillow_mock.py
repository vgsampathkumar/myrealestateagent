import pytest

from backend.zillow_mock import get_mock_listings, normalize_lot_size, detect_east_facing


def test_normalize_lot_size_sqft_boundary():
    lot = {"value": 10890, "unit": "sqft"}
    norm = normalize_lot_size(lot)
    assert norm is not None
    # exact 10890 sqft -> 0.25 acres
    assert abs(norm["acres"] - 0.25) < 1e-9
    assert norm["rounded"] == 0.25


def test_normalize_lot_size_under_over():
    assert normalize_lot_size({"value": 10889, "unit": "sqft"})["acres"] < 0.25
    assert normalize_lot_size({"value": 10891, "unit": "sqft"})["acres"] > 0.25


@pytest.mark.parametrize("desc,expected", [
    ("East-facing backyard", True),
    ("Not east-facing at all", False),
    ("Faces E.", True),
    ("Near Eastwood Park", False),
])
def test_detect_east_facing_various(desc, expected):
    listing = {"description": desc, "orientation": None}
    val, conf = detect_east_facing(listing)
    assert val == expected


def test_get_mock_listings_contains_apex():
    items = get_mock_listings()
    assert any(li for li in items if li["address"]["city"].lower() in ("apex", "cary"))
