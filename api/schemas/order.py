from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List


class OrderCreate(BaseModel):
    """Order creation schema."""
    phone_number: str = Field(..., min_length=10, max_length=20, description="Customer phone number")
    plan_type: str = Field(..., description="Plan type: prepaid or postpaid")
    accessories: Optional[List[str]] = Field(default=None, description="Optional accessories list")
    description: Optional[str] = Field(default=None, description="Order description")
    contract_term: Optional[str] = Field(default=None, description="Contract term e.g. 12 months")
    has_existing_line: bool = Field(default=False, description="Whether customer has existing line")


class OrderStatusUpdate(BaseModel):
    """Order status update schema."""
    status: str = Field(..., description="New status: placed, confirmed, processing, shipping, delivered, cancelled")


class OrderResponse(BaseModel):
    """Order response schema."""
    id: int
    customer_id: int
    phone_number: str
    plan_type: str
    status: str
    accessories: Optional[List[str]] = None
    description: Optional[str] = None
    contract_term: Optional[str] = None
    has_existing_line: bool
    created_at: datetime
    updated_at: datetime

    @field_validator("accessories", mode="before")
    @classmethod
    def parse_accessories(cls, value):
        if isinstance(value, str):
            return value.split(",") if value else []
        return value

    model_config = {
        "from_attributes": True
    }