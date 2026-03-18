"""Stub Zillow client for future integration.

This is a lightweight placeholder used by the backend until a real API client
is implemented. It exposes a `fetch_listings` coroutine compatible interface.
"""
from typing import List, Dict

async def fetch_listings(query: Dict) -> List[Dict]:
    """Fetch listings from Zillow (mock/stub).

    Args:
        query: dict containing location filters (city/zip/bbox)

    Returns:
        List of raw listing dicts.
    """
    # Placeholder: real implementation will call provider API.
    return []
