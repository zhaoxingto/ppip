from __future__ import annotations

from typing import Any, Iterable
from uuid import UUID

from sqlalchemy import select, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Customer, FinanceAccount, MeasureUnit, FinishedProduct, RawMaterial, Supplier, TerminalCustomer, Warehouse
from app.schemas import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
    TerminalCustomerCreate,
    TerminalCustomerResponse,
    TerminalCustomerUpdate,
    FinanceAccountCreate,
    FinanceAccountResponse,
    FinanceAccountUpdate,
    MeasureUnitCreate,
    MeasureUnitResponse,
    MeasureUnitUpdate,
    FinishedProductCreate,
    FinishedProductResponse,
    FinishedProductUpdate,
    PaginatedFinishedProductResponse,
    PaginatedRawMaterialResponse,
    RawMaterialCreate,
    RawMaterialResponse,
    RawMaterialUpdate,
    SupplierCreate,
    SupplierResponse,
    SupplierUpdate,
    WarehouseCreate,
    WarehouseResponse,
    WarehouseUpdate,
)
from app.services.logging import LogRecord, TenantLogManager
from app.utils import errors


def _list_entities(session: AsyncSession, model, tenant_id: UUID):
    return session.execute(
        select(model)
        .where(model.tenant_id == tenant_id)
        .order_by(model.created_at.desc())
    )


class BasicSettingsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.log_manager = TenantLogManager(session)

    async def _handle_integrity_error(self, exc: IntegrityError, entity_name: str) -> None:
        detail = str(exc.orig).lower()
        if "uq_" in detail or "unique" in detail:
            errors.conflict(f"{entity_name}已存在", f"{entity_name} already exists")
        errors.server_error(f"{entity_name}操作失败", f"{entity_name} operation failed")

    async def list_suppliers(self, tenant_id: UUID) -> list[SupplierResponse]:
        result = await _list_entities(self.session, Supplier, tenant_id)
        return [
            SupplierResponse(
                supplier_id=str(obj.supplier_id),
                name=obj.name,
                code=obj.code,
                contact_name=obj.contact_name,
                contact_phone=obj.contact_phone,
                email=obj.email,
                address=obj.address,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]

    async def create_supplier(self, tenant, actor, payload: SupplierCreate) -> SupplierResponse:
        supplier = Supplier(
            tenant_id=tenant.tenant_id,
            name=payload.name,
            code=payload.code,
            contact_name=payload.contact_name,
            contact_phone=payload.contact_phone,
            email=payload.email,
            address=payload.address,
            note=payload.note,
        )
        self.session.add(supplier)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "供应商")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="supplier_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"supplier_id": str(supplier.supplier_id), "name": supplier.name},
            ),
        )
        return SupplierResponse(
            supplier_id=str(supplier.supplier_id),
            name=supplier.name,
            code=supplier.code,
            contact_name=supplier.contact_name,
            contact_phone=supplier.contact_phone,
            email=supplier.email,
            address=supplier.address,
            note=supplier.note,
            created_at=supplier.created_at,
            updated_at=supplier.updated_at,
        )

    async def update_supplier(self, tenant, actor, supplier_id: UUID, payload: SupplierUpdate) -> SupplierResponse:
        supplier = await self.session.get(Supplier, supplier_id)
        if not supplier or supplier.tenant_id != tenant.tenant_id:
            errors.not_found("供应商不存在", "Supplier not found")
        for field, value in payload.model_dump().items():
            setattr(supplier, field, value)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "供应商")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="supplier_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"supplier_id": str(supplier.supplier_id), "changes": payload.model_dump()},
            ),
        )
        return SupplierResponse(
            supplier_id=str(supplier.supplier_id),
            name=supplier.name,
            code=supplier.code,
            contact_name=supplier.contact_name,
            contact_phone=supplier.contact_phone,
            email=supplier.email,
            address=supplier.address,
            note=supplier.note,
            created_at=supplier.created_at,
            updated_at=supplier.updated_at,
        )

    async def delete_supplier(self, tenant, actor, supplier_id: UUID) -> None:
        supplier = await self.session.get(Supplier, supplier_id)
        if not supplier or supplier.tenant_id != tenant.tenant_id:
            errors.not_found("供应商不存在", "Supplier not found")
        await self.session.delete(supplier)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="supplier_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"supplier_id": str(supplier_id)},
            ),
        )

    async def list_finished_products(
        self,
        tenant_id: UUID,
        keyword: str | None,
        page: int,
        page_size: int,
    ) -> PaginatedFinishedProductResponse:
        filters = [FinishedProduct.tenant_id == tenant_id]
        if keyword:
            keyword = keyword.strip()
            if keyword:
                like = f"%{keyword}%"
                filters.append(
                    or_(
                        FinishedProduct.name.ilike(like),
                        FinishedProduct.spec.ilike(like),
                        FinishedProduct.color.ilike(like),
                        FinishedProduct.size.ilike(like),
                        FinishedProduct.cover_board.ilike(like),
                    )
                )
        total_stmt = select(func.count()).select_from(FinishedProduct).where(*filters)
        total = await self.session.scalar(total_stmt) or 0
        result = await self.session.execute(
            select(FinishedProduct)
                .where(*filters)
                .order_by(FinishedProduct.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
        )
        items = [
            FinishedProductResponse(
                product_id=str(obj.product_id),
                name=obj.name,
                size=obj.size,
                spec=obj.spec,
                color=obj.color,
                cover_board=obj.cover_board,
                trim=obj.trim,
                lock_hole=obj.lock_hole,
                status=obj.status,
                price=obj.price,
                quantity=obj.quantity,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]
        return PaginatedFinishedProductResponse(items=items, total=total, page=page, page_size=page_size)

    async def create_finished_product(
        self,
        tenant,
        actor,
        payload: FinishedProductCreate,
    ) -> FinishedProductResponse:
        product = FinishedProduct(
            tenant_id=tenant.tenant_id,
            name=payload.name,
            size=payload.size,
            spec=payload.spec,
            color=payload.color,
            cover_board=payload.cover_board,
            trim=payload.trim,
            lock_hole=payload.lock_hole,
            status=payload.status or "ACTIVE",
            price=payload.price,
            quantity=payload.quantity,
        )
        self.session.add(product)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "成品")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="finished_product_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"product_id": str(product.product_id), "name": product.name},
            ),
        )
        return FinishedProductResponse(
            product_id=str(product.product_id),
            name=product.name,
            size=product.size,
            spec=product.spec,
            color=product.color,
            cover_board=product.cover_board,
            trim=product.trim,
            lock_hole=product.lock_hole,
            status=product.status,
            price=product.price,
            quantity=product.quantity,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )

    async def update_finished_product(
        self,
        tenant,
        actor,
        product_id: UUID,
        payload: FinishedProductUpdate,
    ) -> FinishedProductResponse:
        product = await self.session.get(FinishedProduct, product_id)
        if not product or product.tenant_id != tenant.tenant_id:
            errors.not_found("成品不存在", "Finished product not found")
        for field, value in payload.model_dump().items():
            setattr(product, field, value)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "成品")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="finished_product_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"product_id": str(product.product_id), "changes": payload.model_dump()},
            ),
        )
        return FinishedProductResponse(
            product_id=str(product.product_id),
            name=product.name,
            size=product.size,
            spec=product.spec,
            color=product.color,
            cover_board=product.cover_board,
            trim=product.trim,
            lock_hole=product.lock_hole,
            status=product.status,
            price=product.price,
            quantity=product.quantity,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )

    async def delete_finished_product(self, tenant, actor, product_id: UUID) -> None:
        product = await self.session.get(FinishedProduct, product_id)
        if not product or product.tenant_id != tenant.tenant_id:
            errors.not_found("成品不存在", "Finished product not found")
        await self.session.delete(product)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="finished_product_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"product_id": str(product_id)},
            ),
        )

    async def list_raw_materials(
        self,
        tenant_id: UUID,
        keyword: str | None,
        page: int,
        page_size: int,
    ) -> PaginatedRawMaterialResponse:
        filters = [RawMaterial.tenant_id == tenant_id]
        if keyword:
            keyword = keyword.strip()
            if keyword:
                like = f"%{keyword}%"
                filters.append(
                    or_(
                        RawMaterial.name.ilike(like),
                        RawMaterial.code.ilike(like),
                        RawMaterial.spec.ilike(like),
                        RawMaterial.unit.ilike(like),
                        RawMaterial.remark.ilike(like),
                    )
                )
        total_stmt = select(func.count()).select_from(RawMaterial).where(*filters)
        total = await self.session.scalar(total_stmt) or 0
        result = await self.session.execute(
            select(RawMaterial)
                .where(*filters)
                .order_by(RawMaterial.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
        )
        items = [
            RawMaterialResponse(
                material_id=str(obj.material_id),
                name=obj.name,
                code=obj.code,
                spec=obj.spec,
                unit=obj.unit,
                status=obj.status,
                price=obj.price,
                quantity=obj.quantity,
                remark=obj.remark,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]
        return PaginatedRawMaterialResponse(items=items, total=total, page=page, page_size=page_size)

    async def create_raw_material(
        self,
        tenant,
        actor,
        payload: RawMaterialCreate,
    ) -> RawMaterialResponse:
        material = RawMaterial(
            tenant_id=tenant.tenant_id,
            name=payload.name,
            code=payload.code,
            spec=payload.spec,
            unit=payload.unit,
            status=payload.status or "ACTIVE",
            price=payload.price,
            quantity=payload.quantity,
            remark=payload.remark,
        )
        self.session.add(material)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "原料")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="raw_material_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"material_id": str(material.material_id), "name": material.name},
            ),
        )
        return RawMaterialResponse(
            material_id=str(material.material_id),
            name=material.name,
            code=material.code,
            spec=material.spec,
            unit=material.unit,
            status=material.status,
            price=material.price,
            quantity=material.quantity,
            remark=material.remark,
            created_at=material.created_at,
            updated_at=material.updated_at,
        )

    async def update_raw_material(
        self,
        tenant,
        actor,
        material_id: UUID,
        payload: RawMaterialUpdate,
    ) -> RawMaterialResponse:
        material = await self.session.get(RawMaterial, material_id)
        if not material or material.tenant_id != tenant.tenant_id:
            errors.not_found("原料不存在", "Raw material not found")
        for field, value in payload.model_dump().items():
            setattr(material, field, value)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "原料")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="raw_material_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"material_id": str(material.material_id), "changes": payload.model_dump()},
            ),
        )
        return RawMaterialResponse(
            material_id=str(material.material_id),
            name=material.name,
            code=material.code,
            spec=material.spec,
            unit=material.unit,
            status=material.status,
            price=material.price,
            quantity=material.quantity,
            remark=material.remark,
            created_at=material.created_at,
            updated_at=material.updated_at,
        )

    async def delete_raw_material(self, tenant, actor, material_id: UUID) -> None:
        material = await self.session.get(RawMaterial, material_id)
        if not material or material.tenant_id != tenant.tenant_id:
            errors.not_found("原料不存在", "Raw material not found")
        await self.session.delete(material)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="raw_material_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"material_id": str(material_id)},
            ),
        )

    async def list_customers(self, tenant_id: UUID) -> list[CustomerResponse]:
        result = await _list_entities(self.session, Customer, tenant_id)
        return [
            CustomerResponse(
                customer_id=str(obj.customer_id),
                name=obj.name,
                code=obj.code,
                contact_name=obj.contact_name,
                contact_phone=obj.contact_phone,
                email=obj.email,
                address=obj.address,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]

    async def create_customer(self, tenant, actor, payload: CustomerCreate) -> CustomerResponse:
        customer = Customer(
            tenant_id=tenant.tenant_id,
            name=payload.name,
            code=payload.code,
            contact_name=payload.contact_name,
            contact_phone=payload.contact_phone,
            email=payload.email,
            address=payload.address,
            note=payload.note,
        )
        self.session.add(customer)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "客户")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="customer_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"customer_id": str(customer.customer_id), "name": customer.name},
            ),
        )
        return CustomerResponse(
            customer_id=str(customer.customer_id),
            name=customer.name,
            code=customer.code,
            contact_name=customer.contact_name,
            contact_phone=customer.contact_phone,
            email=customer.email,
            address=customer.address,
            note=customer.note,
            created_at=customer.created_at,
            updated_at=customer.updated_at,
        )

    async def update_customer(self, tenant, actor, customer_id: UUID, payload: CustomerUpdate) -> CustomerResponse:
        customer = await self.session.get(Customer, customer_id)
        if not customer or customer.tenant_id != tenant.tenant_id:
            errors.not_found("客户不存在", "Customer not found")
        for field, value in payload.model_dump().items():
            setattr(customer, field, value)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "客户")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="customer_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"customer_id": str(customer.customer_id), "changes": payload.model_dump()},
            ),
        )
        return CustomerResponse(
            customer_id=str(customer.customer_id),
            name=customer.name,
            code=customer.code,
            contact_name=customer.contact_name,
            contact_phone=customer.contact_phone,
            email=customer.email,
            address=customer.address,
            note=customer.note,
            created_at=customer.created_at,
            updated_at=customer.updated_at,
        )

    async def delete_customer(self, tenant, actor, customer_id: UUID) -> None:
        customer = await self.session.get(Customer, customer_id)
        if not customer or customer.tenant_id != tenant.tenant_id:
            errors.not_found("客户不存在", "Customer not found")
        await self.session.delete(customer)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="customer_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"customer_id": str(customer_id)},
            ),
        )

    async def list_terminal_customers(self, tenant_id: UUID, customer_id: UUID | None = None) -> list[TerminalCustomerResponse]:
        stmt = (
            select(TerminalCustomer)
            .where(TerminalCustomer.tenant_id == tenant_id)
            .order_by(TerminalCustomer.created_at.desc())
        )
        if customer_id:
            stmt = stmt.where(TerminalCustomer.customer_id == customer_id)
        result = await self.session.execute(stmt)
        return [
            TerminalCustomerResponse(
                terminal_customer_id=str(obj.terminal_customer_id),
                customer_id=str(obj.customer_id),
                name=obj.name,
                contact_name=obj.contact_name,
                contact_phone=obj.contact_phone,
                address=obj.address,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]

    async def create_terminal_customer(self, tenant, actor, payload: TerminalCustomerCreate) -> TerminalCustomerResponse:
        await self._ensure_customer(tenant.tenant_id, payload.customer_id)
        terminal_customer = TerminalCustomer(
            tenant_id=tenant.tenant_id,
            customer_id=payload.customer_id,
            name=payload.name,
            contact_name=payload.contact_name,
            contact_phone=payload.contact_phone,
            address=payload.address,
            note=payload.note,
        )
        self.session.add(terminal_customer)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "终端客户")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="terminal_customer_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={
                    "terminal_customer_id": str(terminal_customer.terminal_customer_id),
                    "customer_id": str(terminal_customer.customer_id),
                    "name": terminal_customer.name,
                },
            ),
        )
        return TerminalCustomerResponse(
            terminal_customer_id=str(terminal_customer.terminal_customer_id),
            customer_id=str(terminal_customer.customer_id),
            name=terminal_customer.name,
            contact_name=terminal_customer.contact_name,
            contact_phone=terminal_customer.contact_phone,
            address=terminal_customer.address,
            note=terminal_customer.note,
            created_at=terminal_customer.created_at,
            updated_at=terminal_customer.updated_at,
        )

    async def update_terminal_customer(
        self,
        tenant,
        actor,
        terminal_customer_id: UUID,
        payload: TerminalCustomerUpdate,
    ) -> TerminalCustomerResponse:
        terminal_customer = await self.session.get(TerminalCustomer, terminal_customer_id)
        if not terminal_customer or terminal_customer.tenant_id != tenant.tenant_id:
            errors.not_found("终端客户不存在", "Terminal customer not found")
        update_data = payload.model_dump()
        new_customer_id = update_data.get("customer_id")
        if new_customer_id:
            await self._ensure_customer(tenant.tenant_id, new_customer_id)
            terminal_customer.customer_id = new_customer_id
        for field in ("name", "contact_name", "contact_phone", "address", "note"):
            setattr(terminal_customer, field, update_data.get(field))
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "终端客户")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="terminal_customer_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={
                    "terminal_customer_id": str(terminal_customer.terminal_customer_id),
                    "changes": update_data,
                },
            ),
        )
        return TerminalCustomerResponse(
            terminal_customer_id=str(terminal_customer.terminal_customer_id),
            customer_id=str(terminal_customer.customer_id),
            name=terminal_customer.name,
            contact_name=terminal_customer.contact_name,
            contact_phone=terminal_customer.contact_phone,
            address=terminal_customer.address,
            note=terminal_customer.note,
            created_at=terminal_customer.created_at,
            updated_at=terminal_customer.updated_at,
        )

    async def delete_terminal_customer(self, tenant, actor, terminal_customer_id: UUID) -> None:
        terminal_customer = await self.session.get(TerminalCustomer, terminal_customer_id)
        if not terminal_customer or terminal_customer.tenant_id != tenant.tenant_id:
            errors.not_found("终端客户不存在", "Terminal customer not found")
        await self.session.delete(terminal_customer)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="terminal_customer_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"terminal_customer_id": str(terminal_customer_id)},
            ),
        )

    async def list_units(self, tenant_id: UUID) -> list[MeasureUnitResponse]:
        result = await _list_entities(self.session, MeasureUnit, tenant_id)
        return [
            MeasureUnitResponse(
                unit_id=str(obj.unit_id),
                name=obj.name,
                symbol=obj.symbol,
                description=obj.description,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]

    async def create_unit(self, tenant, actor, payload: MeasureUnitCreate) -> MeasureUnitResponse:
        unit = MeasureUnit(
            tenant_id=tenant.tenant_id,
            name=payload.name,
            symbol=payload.symbol,
            description=payload.description,
        )
        self.session.add(unit)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "计量单位")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="unit_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"unit_id": str(unit.unit_id), "name": unit.name},
            ),
        )
        return MeasureUnitResponse(
            unit_id=str(unit.unit_id),
            name=unit.name,
            symbol=unit.symbol,
            description=unit.description,
            created_at=unit.created_at,
            updated_at=unit.updated_at,
        )

    async def update_unit(self, tenant, actor, unit_id: UUID, payload: MeasureUnitUpdate) -> MeasureUnitResponse:
        unit = await self.session.get(MeasureUnit, unit_id)
        if not unit or unit.tenant_id != tenant.tenant_id:
            errors.not_found("计量单位不存在", "Measure unit not found")
        for field, value in payload.model_dump().items():
            setattr(unit, field, value)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "计量单位")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="unit_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"unit_id": str(unit.unit_id), "changes": payload.model_dump()},
            ),
        )
        return MeasureUnitResponse(
            unit_id=str(unit.unit_id),
            name=unit.name,
            symbol=unit.symbol,
            description=unit.description,
            created_at=unit.created_at,
            updated_at=unit.updated_at,
        )

    async def delete_unit(self, tenant, actor, unit_id: UUID) -> None:
        unit = await self.session.get(MeasureUnit, unit_id)
        if not unit or unit.tenant_id != tenant.tenant_id:
            errors.not_found("计量单位不存在", "Measure unit not found")
        await self.session.delete(unit)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="unit_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"unit_id": str(unit_id)},
            ),
        )

    async def list_warehouses(self, tenant_id: UUID) -> list[WarehouseResponse]:
        result = await _list_entities(self.session, Warehouse, tenant_id)
        return [
            WarehouseResponse(
                warehouse_id=str(obj.warehouse_id),
                name=obj.name,
                code=obj.code,
                manager=obj.manager,
                phone=obj.phone,
                address=obj.address,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]

    async def create_warehouse(self, tenant, actor, payload: WarehouseCreate) -> WarehouseResponse:
        warehouse = Warehouse(
            tenant_id=tenant.tenant_id,
            name=payload.name,
            code=payload.code,
            manager=payload.manager,
            phone=payload.phone,
            address=payload.address,
            note=payload.note,
        )
        self.session.add(warehouse)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "仓库")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="warehouse_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"warehouse_id": str(warehouse.warehouse_id), "name": warehouse.name},
            ),
        )
        return WarehouseResponse(
            warehouse_id=str(warehouse.warehouse_id),
            name=warehouse.name,
            code=warehouse.code,
            manager=warehouse.manager,
            phone=warehouse.phone,
            address=warehouse.address,
            note=warehouse.note,
            created_at=warehouse.created_at,
            updated_at=warehouse.updated_at,
        )

    async def update_warehouse(self, tenant, actor, warehouse_id: UUID, payload: WarehouseUpdate) -> WarehouseResponse:
        warehouse = await self.session.get(Warehouse, warehouse_id)
        if not warehouse or warehouse.tenant_id != tenant.tenant_id:
            errors.not_found("仓库不存在", "Warehouse not found")
        for field, value in payload.model_dump().items():
            setattr(warehouse, field, value)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "仓库")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="warehouse_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"warehouse_id": str(warehouse.warehouse_id), "changes": payload.model_dump()},
            ),
        )
        return WarehouseResponse(
            warehouse_id=str(warehouse.warehouse_id),
            name=warehouse.name,
            code=warehouse.code,
            manager=warehouse.manager,
            phone=warehouse.phone,
            address=warehouse.address,
            note=warehouse.note,
            created_at=warehouse.created_at,
            updated_at=warehouse.updated_at,
        )

    async def delete_warehouse(self, tenant, actor, warehouse_id: UUID) -> None:
        warehouse = await self.session.get(Warehouse, warehouse_id)
        if not warehouse or warehouse.tenant_id != tenant.tenant_id:
            errors.not_found("仓库不存在", "Warehouse not found")
        await self.session.delete(warehouse)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="warehouse_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"warehouse_id": str(warehouse_id)},
            ),
        )

    async def list_accounts(self, tenant_id: UUID) -> list[FinanceAccountResponse]:
        result = await _list_entities(self.session, FinanceAccount, tenant_id)
        return [
            FinanceAccountResponse(
                account_id=str(obj.account_id),
                name=obj.name,
                code=obj.code,
                bank_name=obj.bank_name,
                account_number=obj.account_number,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
            for obj in result.scalars().all()
        ]

    async def create_account(self, tenant, actor, payload: FinanceAccountCreate) -> FinanceAccountResponse:
        account = FinanceAccount(
            tenant_id=tenant.tenant_id,
            name=payload.name,
            code=payload.code,
            bank_name=payload.bank_name,
            account_number=payload.account_number,
            note=payload.note,
        )
        self.session.add(account)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "账户")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="finance_account_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"account_id": str(account.account_id), "name": account.name},
            ),
        )
        return FinanceAccountResponse(
            account_id=str(account.account_id),
            name=account.name,
            code=account.code,
            bank_name=account.bank_name,
            account_number=account.account_number,
            note=account.note,
            created_at=account.created_at,
            updated_at=account.updated_at,
        )

    async def update_account(self, tenant, actor, account_id: UUID, payload: FinanceAccountUpdate) -> FinanceAccountResponse:
        account = await self.session.get(FinanceAccount, account_id)
        if not account or account.tenant_id != tenant.tenant_id:
            errors.not_found("账户不存在", "Account not found")
        for field, value in payload.model_dump().items():
            setattr(account, field, value)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            await self.session.rollback()
            await self.session.begin()
            await self._handle_integrity_error(exc, "账户")
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="finance_account_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"account_id": str(account.account_id), "changes": payload.model_dump()},
            ),
        )
        return FinanceAccountResponse(
            account_id=str(account.account_id),
            name=account.name,
            code=account.code,
            bank_name=account.bank_name,
            account_number=account.account_number,
            note=account.note,
            created_at=account.created_at,
            updated_at=account.updated_at,
        )

    async def delete_account(self, tenant, actor, account_id: UUID) -> None:
        account = await self.session.get(FinanceAccount, account_id)
        if not account or account.tenant_id != tenant.tenant_id:
            errors.not_found("账户不存在", "Account not found")
        await self.session.delete(account)
        await self.session.flush()
        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="finance_account_deleted",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={"account_id": str(account_id)},
            ),
        )

    async def _ensure_customer(self, tenant_id: UUID, customer_id: UUID) -> Customer:
        customer = await self.session.get(Customer, customer_id)
        if not customer or customer.tenant_id != tenant_id:
            errors.not_found("客户不存在", "Customer not found")
        return customer
