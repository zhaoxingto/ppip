from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.base import Customer, Order, OrderItem, Tenant, utcnow
from app.schemas import OrderCreate, OrderItemCreate, OrderItemResponse, OrderResponse, OrderUpdate
from app.utils import errors


class OrderService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_next_order_number(self, tenant_id: UUID) -> str:
        return await self._generate_order_number(tenant_id)

    async def list_orders(self, tenant_id: UUID) -> list[OrderResponse]:
        result = await self.session.execute(
            select(Order)
                .where(Order.tenant_id == tenant_id)
                .options(selectinload(Order.items), selectinload(Order.customer))
                .order_by(Order.created_at.desc())
        )
        return [self._serialize_order(order) for order in result.scalars().all()]

    async def get_order(self, tenant_id: UUID, order_id: UUID) -> OrderResponse:
        order = await self._load_order(tenant_id, order_id)
        return self._serialize_order(order)

    async def create_order(self, tenant: Tenant, payload: OrderCreate) -> OrderResponse:
        await self._ensure_customer(tenant.tenant_id, payload.customer_id)
        order_number = payload.order_number or await self._generate_order_number(tenant.tenant_id)
        paid_amount = Decimal(payload.paid_amount) if payload.paid_amount is not None else Decimal("0")
        order = Order(
            tenant_id=tenant.tenant_id,
            customer_id=payload.customer_id,
            order_number=order_number,
            order_date=payload.order_date or utcnow(),
            payment_method=payload.payment_method,
            order_status=payload.order_status,
            payment_status=payload.payment_status,
            work_order=payload.work_order,
            paid_amount=paid_amount,
            note=payload.note,
        )
        order.items = [self._build_item(tenant.tenant_id, item) for item in payload.items]
        self._apply_totals(order, paid_amount)
        self.session.add(order)
        try:
            await self.session.flush()
            await self.session.refresh(order, attribute_names=["customer", "items"])
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            self._handle_integrity_error(exc)
        return self._serialize_order(order)

    async def update_order(self, tenant: Tenant, order_id: UUID, payload: OrderUpdate) -> OrderResponse:
        order = await self._load_order(tenant.tenant_id, order_id)
        update_data = payload.model_dump(exclude_unset=True)

        if "customer_id" in update_data and update_data["customer_id"]:
            await self._ensure_customer(tenant.tenant_id, update_data["customer_id"])
            order.customer_id = update_data["customer_id"]

        if "order_number" in update_data and update_data["order_number"]:
            order.order_number = update_data["order_number"]

        for field in ("order_date", "order_status", "payment_status"):
            if field in update_data and update_data[field] is not None:
                setattr(order, field, update_data[field])

        for field in ("payment_method", "note", "work_order"):
            if field in update_data:
                setattr(order, field, update_data[field])

        paid_amount: Decimal | None = None
        if "paid_amount" in update_data and update_data["paid_amount"] is not None:
            paid_amount = Decimal(update_data["paid_amount"])
            order.paid_amount = paid_amount

        if "items" in update_data:
            raw_items = update_data["items"] or []
            if not raw_items:
                errors.bad_request("订单至少需要包含一条商品记录", "Order items required")
            order.items.clear()
            for item_payload in raw_items:
                item_model = item_payload if isinstance(item_payload, OrderItemCreate) else OrderItemCreate(**item_payload)
                order.items.append(self._build_item(tenant.tenant_id, item_model))
            effective_paid = paid_amount if paid_amount is not None else order.paid_amount
            self._apply_totals(order, effective_paid)
        elif paid_amount is not None:
            self._apply_totals(order, paid_amount)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            self._handle_integrity_error(exc)
        return self._serialize_order(order)

    async def delete_order(self, tenant_id: UUID, order_id: UUID) -> None:
        order = await self._load_order(tenant_id, order_id)
        await self.session.delete(order)
        await self.session.flush()

    async def _ensure_customer(self, tenant_id: UUID, customer_id: UUID) -> Customer:
        customer = await self.session.get(Customer, customer_id)
        if not customer or customer.tenant_id != tenant_id:
            errors.not_found("客户不存在", "Customer not found")
        return customer

    async def _load_order(self, tenant_id: UUID, order_id: UUID) -> Order:
        result = await self.session.execute(
            select(Order)
                .where(Order.order_id == order_id, Order.tenant_id == tenant_id)
                .options(selectinload(Order.items), selectinload(Order.customer))
        )
        order = result.scalar_one_or_none()
        if not order:
            errors.not_found("订单不存在", "Order not found")
        return order

    def _serialize_order(self, order: Order) -> OrderResponse:
        return OrderResponse(
            order_id=str(order.order_id),
            order_number=order.order_number,
            customer_id=order.customer_id,
            customer_name=order.customer.name if order.customer else None,
            order_date=order.order_date,
            payment_method=order.payment_method,
            order_status=order.order_status,
            payment_status=order.payment_status,
            work_order=order.work_order,
            total_amount=float(order.total_amount),
            paid_amount=float(order.paid_amount),
            note=order.note,
            created_at=order.created_at,
            updated_at=order.updated_at,
            items=[self._serialize_item(item) for item in order.items],
        )

    def _serialize_item(self, item: OrderItem) -> OrderItemResponse:
        return OrderItemResponse(
            item_id=str(item.item_id),
            product_id=item.product_id,
            product_name=item.product_name,
            color=item.color,
            size=item.size,
            quantity=float(item.quantity) if item.quantity is not None else None,
            price=float(item.price) if item.price is not None else None,
            note=item.note,
            custom_field1=item.custom_field1,
            custom_field2=item.custom_field2,
            custom_field3=item.custom_field3,
            created_at=item.created_at,
        )

    def _build_item(self, tenant_id: UUID, payload: OrderItemCreate) -> OrderItem:
        return OrderItem(
            tenant_id=tenant_id,
            product_id=payload.product_id,
            product_name=payload.product_name,
            color=payload.color,
            size=payload.size,
            quantity=payload.quantity,
            price=payload.price,
            note=payload.note,
            custom_field1=payload.custom_field1,
            custom_field2=payload.custom_field2,
            custom_field3=payload.custom_field3,
        )

    async def _generate_order_number(self, tenant_id: UUID) -> str:
        prefix = utcnow().strftime("SO%Y%m%d")
        result = await self.session.execute(
            select(Order.order_number)
                .where(Order.tenant_id == tenant_id, Order.order_number.like(f"{prefix}%"))
                .order_by(Order.order_number.desc())
                .limit(1)
        )
        last_number = result.scalar_one_or_none()
        sequence = 1
        if last_number and last_number.startswith(prefix):
            suffix = last_number.removeprefix(prefix)
            if suffix.isdigit():
                sequence = int(suffix) + 1
        return f"{prefix}{sequence:04d}"

    def _handle_integrity_error(self, exc: IntegrityError) -> None:
        detail = str(exc.orig).lower()
        if "uq_orders_tenant_order_number" in detail or "order_number" in detail:
            errors.conflict("订单编号重复", "Order number already exists")
        errors.server_error("订单操作失败", "Order operation failed")

    def _apply_totals(self, order: Order, paid_amount: Decimal | None) -> None:
        total = Decimal("0")
        for item in order.items:
            price = Decimal(item.price or 0)
            quantity = Decimal(item.quantity or 0) if item.quantity is not None else Decimal("1")
            total += price * quantity
        order.total_amount = total
        if paid_amount is not None:
            order.paid_amount = paid_amount
        order.payment_status = "paid" if order.paid_amount >= order.total_amount else "unpaid"
