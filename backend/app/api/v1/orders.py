from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.schemas import OrderCreate, OrderResponse, OrderUpdate
from app.services.orders import OrderService
from app.utils.deps import get_current_context

router = APIRouter(prefix="/orders", tags=["orders"])


def get_order_service(session: AsyncSession = Depends(get_async_session)) -> OrderService:
    return OrderService(session)


@router.get("", response_model=list[OrderResponse])
async def list_orders(
    context=Depends(get_current_context),
    service: OrderService = Depends(get_order_service),
) -> list[OrderResponse]:
    _, tenant, _ = context
    return await service.list_orders(tenant.tenant_id)


@router.get("/next-number")
async def get_next_order_number(
    context=Depends(get_current_context),
    service: OrderService = Depends(get_order_service),
) -> dict[str, str]:
    _, tenant, _ = context
    order_number = await service.get_next_order_number(tenant.tenant_id)
    return {"order_number": order_number}


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: OrderCreate,
    context=Depends(get_current_context),
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    _, tenant, _ = context
    result = await service.create_order(tenant, payload)
    await service.session.commit()
    return result


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: UUID,
    context=Depends(get_current_context),
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    _, tenant, _ = context
    return await service.get_order(tenant.tenant_id, order_id)


@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: UUID,
    payload: OrderUpdate,
    context=Depends(get_current_context),
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    _, tenant, _ = context
    result = await service.update_order(tenant, order_id, payload)
    await service.session.commit()
    return result


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(
    order_id: UUID,
    context=Depends(get_current_context),
    service: OrderService = Depends(get_order_service),
) -> None:
    _, tenant, _ = context
    await service.delete_order(tenant.tenant_id, order_id)
    await service.session.commit()
