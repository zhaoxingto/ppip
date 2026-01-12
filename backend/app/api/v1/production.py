from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.schemas import (
    ProductionOrderCreate,
    ProductionOrderProgressUpdate,
    ProductionOrderResponse,
    ProductionProgressResponse,
    ProductionReceiptResponse,
)
from app.services.production import ProductionService
from app.utils.deps import get_current_context

router = APIRouter(prefix="/production", tags=["production"])


def get_production_service(session: AsyncSession = Depends(get_async_session)) -> ProductionService:
    return ProductionService(session)


@router.get("/orders", response_model=list[ProductionOrderResponse])
async def list_production_orders(
    context=Depends(get_current_context),
    service: ProductionService = Depends(get_production_service),
) -> list[ProductionOrderResponse]:
    _, tenant, _ = context
    return await service.list_production_orders(tenant.tenant_id)


@router.post("/orders", response_model=ProductionOrderResponse, status_code=status.HTTP_201_CREATED)
async def create_production_order(
    payload: ProductionOrderCreate,
    context=Depends(get_current_context),
    service: ProductionService = Depends(get_production_service),
) -> ProductionOrderResponse:
    _, tenant, _ = context
    result = await service.create_production_order(tenant, payload)
    await service.session.commit()
    return result


@router.put("/orders/{production_id}/progress", response_model=ProductionProgressResponse)
async def update_production_progress(
    production_id: UUID,
    payload: ProductionOrderProgressUpdate,
    context=Depends(get_current_context),
    service: ProductionService = Depends(get_production_service),
) -> ProductionProgressResponse:
    _, tenant, _ = context
    result = await service.update_progress(tenant.tenant_id, production_id, payload)
    await service.session.commit()
    return result


@router.get("/receipts", response_model=list[ProductionReceiptResponse])
async def list_production_receipts(
    context=Depends(get_current_context),
    service: ProductionService = Depends(get_production_service),
) -> list[ProductionReceiptResponse]:
    _, tenant, _ = context
    return await service.list_receipts(tenant.tenant_id)


@router.post("/receipts/{receipt_id}/confirm", response_model=ProductionReceiptResponse)
async def confirm_production_receipt(
    receipt_id: UUID,
    context=Depends(get_current_context),
    service: ProductionService = Depends(get_production_service),
) -> ProductionReceiptResponse:
    user, tenant, _ = context
    result = await service.confirm_receipt(tenant.tenant_id, receipt_id, user.username)
    await service.session.commit()
    return result
