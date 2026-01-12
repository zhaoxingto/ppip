from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Order, ProductionOrder, ProductionReceipt, Tenant, utcnow
from app.schemas import (
    ProductionMaterial,
    ProductionOrderCreate,
    ProductionOrderProgressUpdate,
    ProductionOrderResponse,
    ProductionProgressResponse,
    ProductionReceiptResponse,
)
from app.utils import errors


class ProductionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_production_orders(self, tenant_id: UUID) -> list[ProductionOrderResponse]:
        result = await self.session.execute(
            select(ProductionOrder)
                .where(ProductionOrder.tenant_id == tenant_id)
                .order_by(ProductionOrder.created_at.desc())
        )
        return [self._serialize_order(order) for order in result.scalars().all()]

    async def list_receipts(self, tenant_id: UUID) -> list[ProductionReceiptResponse]:
        result = await self.session.execute(
            select(ProductionReceipt, ProductionOrder.wo_number)
                .join(ProductionOrder, ProductionReceipt.production_id == ProductionOrder.production_id)
                .where(ProductionReceipt.tenant_id == tenant_id)
                .order_by(ProductionReceipt.created_at.desc())
        )
        return [self._serialize_receipt(receipt, wo_number) for receipt, wo_number in result.all()]

    async def confirm_receipt(self, tenant_id: UUID, receipt_id: UUID, confirmed_by: str) -> ProductionReceiptResponse:
        result = await self.session.execute(
            select(ProductionReceipt, ProductionOrder.wo_number)
                .join(ProductionOrder, ProductionReceipt.production_id == ProductionOrder.production_id)
                .where(ProductionReceipt.receipt_id == receipt_id, ProductionReceipt.tenant_id == tenant_id)
        )
        row = result.one_or_none()
        if not row:
            errors.not_found("入库单不存在", "Receipt not found")
        receipt, wo_number = row
        if receipt.status == "confirmed":
            errors.conflict("入库单已确认", "Receipt already confirmed")
        receipt.status = "confirmed"
        receipt.confirmed_at = utcnow()
        receipt.confirmed_by = confirmed_by
        await self.session.flush()
        return self._serialize_receipt(receipt, wo_number)

    async def create_production_order(self, tenant: Tenant, payload: ProductionOrderCreate) -> ProductionOrderResponse:
        order_numbers = [item.strip() for item in payload.order_numbers if item.strip()]
        if not order_numbers:
            errors.bad_request("缺少订单号", "Order numbers required")
        await self._ensure_orders_exist(tenant.tenant_id, order_numbers)

        wo_number = await self._generate_wo_number(tenant.tenant_id)
        materials = [self._serialize_material(item) for item in payload.materials]
        order = ProductionOrder(
            tenant_id=tenant.tenant_id,
            wo_number=wo_number,
            status="in-progress",
            order_numbers=order_numbers,
            materials=materials,
            total_quantity=Decimal(payload.total_quantity or 0),
            customer_summary=payload.customer_summary,
            product_summary=payload.product_summary,
            analysis=payload.analysis,
            personnel_id=payload.personnel_id,
            personnel_name=payload.personnel_name,
            scheduled_start=payload.scheduled_start,
            scheduled_end=payload.scheduled_end,
            progress=0,
            completed_pieces=Decimal("0"),
            progress_note="待开始",
        )
        self.session.add(order)
        await self._update_orders_status(tenant.tenant_id, order_numbers, "processing", wo_number)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            self._handle_integrity_error(exc)
        return self._serialize_order(order)

    async def update_progress(
        self,
        tenant_id: UUID,
        production_id: UUID,
        payload: ProductionOrderProgressUpdate,
    ) -> ProductionProgressResponse:
        order = await self._load_production_order(tenant_id, production_id)
        order.progress = max(0, min(100, payload.progress))
        if payload.completed_pieces is not None:
            order.completed_pieces = Decimal(payload.completed_pieces)
        else:
            order.completed_pieces = Decimal(order.total_quantity or 0) * Decimal(order.progress) / Decimal(100)
        order.progress_note = payload.note or order.progress_note
        order.last_report_at = utcnow()

        receipt: ProductionReceipt | None = None
        if payload.complete or order.progress >= 100:
            order.status = "completed"
            order.progress = 100
            if order.completed_pieces < order.total_quantity:
                order.completed_pieces = order.total_quantity
            receipt = await self._create_receipt_if_missing(order)
            await self._update_orders_status(tenant_id, order.order_numbers, "finished", order.wo_number)

        await self.session.flush()
        return ProductionProgressResponse(
            order=self._serialize_order(order),
            receipt=self._serialize_receipt(receipt, order.wo_number) if receipt else None,
        )

    async def _ensure_orders_exist(self, tenant_id: UUID, order_numbers: list[str]) -> None:
        result = await self.session.execute(
            select(Order.order_number)
                .where(Order.tenant_id == tenant_id, Order.order_number.in_(order_numbers))
        )
        existing = {row[0] for row in result.all()}
        missing = [number for number in order_numbers if number not in existing]
        if missing:
            errors.not_found("订单不存在", f"Orders not found: {', '.join(missing)}")

    async def _update_orders_status(self, tenant_id: UUID, order_numbers: list[str], status: str, wo_number: str) -> None:
        result = await self.session.execute(
            select(Order)
                .where(Order.tenant_id == tenant_id, Order.order_number.in_(order_numbers))
        )
        orders = result.scalars().all()
        for order in orders:
            order.order_status = status
            order.work_order = wo_number

    async def _load_production_order(self, tenant_id: UUID, production_id: UUID) -> ProductionOrder:
        result = await self.session.execute(
            select(ProductionOrder)
                .where(ProductionOrder.production_id == production_id, ProductionOrder.tenant_id == tenant_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            errors.not_found("加工单不存在", "Production order not found")
        return order

    async def _create_receipt_if_missing(self, order: ProductionOrder) -> ProductionReceipt:
        result = await self.session.execute(
            select(ProductionReceipt)
                .where(ProductionReceipt.production_id == order.production_id, ProductionReceipt.tenant_id == order.tenant_id)
        )
        existing = result.scalar_one_or_none()
        if existing:
            return existing
        receipt_number = await self._generate_receipt_number(order.tenant_id)
        receipt = ProductionReceipt(
            tenant_id=order.tenant_id,
            production_id=order.production_id,
            receipt_number=receipt_number,
            status="pending",
            total_quantity=order.total_quantity,
            product_summary=order.product_summary,
            receipt_date=utcnow(),
            notes=f"根据加工单{order.wo_number} 完成{order.total_quantity}件产品入库。",
        )
        self.session.add(receipt)
        return receipt

    async def _generate_wo_number(self, tenant_id: UUID) -> str:
        prefix = utcnow().strftime("PO%Y%m%d")
        result = await self.session.execute(
            select(ProductionOrder.wo_number)
                .where(ProductionOrder.tenant_id == tenant_id, ProductionOrder.wo_number.like(f"{prefix}%"))
                .order_by(ProductionOrder.wo_number.desc())
                .limit(1)
        )
        last_number = result.scalar_one_or_none()
        sequence = 1
        if last_number and last_number.startswith(prefix):
            suffix = last_number.removeprefix(prefix)
            if suffix.isdigit():
                sequence = int(suffix) + 1
        return f"{prefix}{sequence:04d}"

    async def _generate_receipt_number(self, tenant_id: UUID) -> str:
        prefix = utcnow().strftime("IR%Y%m%d")
        result = await self.session.execute(
            select(ProductionReceipt.receipt_number)
                .where(ProductionReceipt.tenant_id == tenant_id, ProductionReceipt.receipt_number.like(f"{prefix}%"))
                .order_by(ProductionReceipt.receipt_number.desc())
                .limit(1)
        )
        last_number = result.scalar_one_or_none()
        sequence = 1
        if last_number and last_number.startswith(prefix):
            suffix = last_number.removeprefix(prefix)
            if suffix.isdigit():
                sequence = int(suffix) + 1
        return f"{prefix}{sequence:04d}"

    def _serialize_order(self, order: ProductionOrder) -> ProductionOrderResponse:
        return ProductionOrderResponse(
            production_id=str(order.production_id),
            wo_number=order.wo_number,
            status=order.status,
            order_numbers=list(order.order_numbers or []),
            materials=[ProductionMaterial(**item) for item in order.materials or []],
            total_quantity=float(order.total_quantity or 0),
            customer_summary=order.customer_summary,
            product_summary=order.product_summary,
            analysis=order.analysis,
            personnel_id=order.personnel_id,
            personnel_name=order.personnel_name,
            scheduled_start=order.scheduled_start,
            scheduled_end=order.scheduled_end,
            progress=order.progress or 0,
            completed_pieces=float(order.completed_pieces or 0),
            last_report_at=order.last_report_at,
            progress_note=order.progress_note,
            created_at=order.created_at,
            updated_at=order.updated_at,
        )

    def _serialize_receipt(self, receipt: ProductionReceipt, wo_number: str) -> ProductionReceiptResponse:
        return ProductionReceiptResponse(
            receipt_id=str(receipt.receipt_id),
            receipt_number=receipt.receipt_number,
            production_id=str(receipt.production_id),
            wo_number=wo_number,
            status=receipt.status,
            total_quantity=float(receipt.total_quantity or 0),
            product_summary=receipt.product_summary,
            receipt_date=receipt.receipt_date,
            notes=receipt.notes,
            confirmed_at=receipt.confirmed_at,
            confirmed_by=receipt.confirmed_by,
            created_at=receipt.created_at,
        )

    def _serialize_material(self, material: ProductionMaterial) -> dict:
        return {
            "material": material.material,
            "unit": material.unit,
            "total_required": material.total_required,
        }

    def _handle_integrity_error(self, exc: IntegrityError) -> None:
        detail = str(exc.orig).lower()
        if "uq_production_orders_tenant_wo_number" in detail or "wo_number" in detail:
            errors.conflict("加工单号重复", "Production order number already exists")
        if "uq_production_receipts_tenant_receipt_number" in detail or "receipt_number" in detail:
            errors.conflict("入库单号重复", "Receipt number already exists")
        errors.server_error("加工单操作失败", "Production order operation failed")
