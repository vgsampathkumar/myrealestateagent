"""Data models for listings."""
from pydantic import BaseModel
from typing import Optional, List


class Address(BaseModel):
    street: Optional[str]
    city: Optional[str]
    zip: Optional[str]


class Listing(BaseModel):
    id: str
    address: Address
    list_price: Optional[int]
    lot_acres: Optional[float]
    orientation: Optional[str]
    description: Optional[str]
