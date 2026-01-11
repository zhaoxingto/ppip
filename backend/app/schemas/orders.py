from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class OrderItemBase(BaseModel):
    product_id: str | None = None
    product_name: str
    color: str | None = None
    size: str | None = None
    quantity: float | None = None
    price: float | None = None
    note: str | None = None
    custom_field1: str | None = None
    custom_field2: str | None = None
    custom_field3: str | None = None


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemResponse(OrderItemBase):
    item_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class OrderBase(BaseModel):
    customer_id: UUID
    order_date: datetime | None = None
    payment_method: str | None = None
    order_status: str = "pending"
    payment_status: Literal["paid", "unpaid"] = "unpaid"
    work_order: str | None = None
    paid_amount: float | None = None
    note: str | None = None


class OrderCreate(OrderBase):
    order_number: str | None = None
    items: list[OrderItemCreate] = Field(..., min_length=1)


class OrderUpdate(BaseModel):
    order_number: str | None = None
    customer_id: UUID | None = None
    order_date: datetime | None = None
    payment_method: str | None = None
    order_status: str | None = None
    payment_status: Literal["paid", "unpaid"] | None = None
    work_order: str | None = None
    paid_amount: float | None = None
    note: str | None = None
    items: list[OrderItemCreate] | None = None


class OrderResponse(OrderBase):
    order_id: str
    order_number: str
    customer_name: str | None = None
    total_amount: float
    paid_amount: float
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemResponse]

    model_config = {"from_attributes": True}


OrderItemCreate.model_rebuild()
OrderCreate.model_rebuild()
OrderUpdate.model_rebuild()
OrderResponse.model_rebuild()
