from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ProductionMaterial(BaseModel):
    material: str
    unit: str | None = None
    total_required: float = Field(..., ge=0)


class ProductionOrderCreate(BaseModel):
    order_numbers: list[str] = Field(..., min_length=1)
    total_quantity: float = Field(..., ge=0)
    materials: list[ProductionMaterial] = Field(default_factory=list)
    customer_summary: str | None = None
    product_summary: str | None = None
    analysis: str | None = None
    personnel_id: str | None = None
    personnel_name: str | None = None
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None


class ProductionOrderProgressUpdate(BaseModel):
    progress: int = Field(..., ge=0, le=100)
    completed_pieces: float | None = Field(default=None, ge=0)
    note: str | None = None
    complete: bool = False


class ProductionOrderResponse(BaseModel):
    production_id: str
    wo_number: str
    status: str
    order_numbers: list[str]
    total_quantity: float
    materials: list[ProductionMaterial]
    customer_summary: str | None = None
    product_summary: str | None = None
    analysis: str | None = None
    personnel_id: str | None = None
    personnel_name: str | None = None
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None
    progress: int
    completed_pieces: float
    last_report_at: datetime | None = None
    progress_note: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProductionReceiptResponse(BaseModel):
    receipt_id: str
    receipt_number: str
    production_id: str
    wo_number: str
    status: str
    total_quantity: float
    product_summary: str | None = None
    receipt_date: datetime
    notes: str | None = None
    confirmed_at: datetime | None = None
    confirmed_by: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProductionProgressResponse(BaseModel):
    order: ProductionOrderResponse
    receipt: ProductionReceiptResponse | None = None


ProductionMaterial.model_rebuild()
ProductionOrderCreate.model_rebuild()
ProductionOrderProgressUpdate.model_rebuild()
ProductionOrderResponse.model_rebuild()
ProductionReceiptResponse.model_rebuild()
ProductionProgressResponse.model_rebuild()
