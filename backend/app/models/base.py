from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def utcnow() -> datetime:
    """返回当前 UTC 时间。"""
    return datetime.now(timezone.utc)


class Tenant(Base):
    __tablename__ = "tenants"

    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="公司名称")
    code: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True, comment="公司编码")
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False, comment="公司状态")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, comment="使用截止时间，为空表示不限期")

    users: Mapped[List["TenantUser"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False, comment="邮箱，用于登录")
    username: Mapped[str] = mapped_column(String(128), nullable=False, comment="用户名/显示名")
    phone: Mapped[Optional[str]] = mapped_column(String(32), comment="联系电话")
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False, comment="密码哈希")
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="user", comment="用户角色")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, comment="最后登录时间")

    tenant_links: Mapped[List["TenantUser"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class TenantUser(Base):
    __tablename__ = "tenant_users"
    __table_args__ = (
        UniqueConstraint("tenant_id", "user_id", name="uq_tenant_users_tenant_user"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    user_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"))
    role_default_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False)
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship(back_populates="users")
    user: Mapped[User] = relationship(back_populates="tenant_links")


class Supplier(Base):
    __tablename__ = "suppliers"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_suppliers_tenant_code"),
        UniqueConstraint("tenant_id", "name", name="uq_suppliers_tenant_name"),
    )

    supplier_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="供应商名称")
    code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="供应商编码")
    contact_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="联系人")
    contact_phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, comment="联系电话")
    email: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="邮箱")
    address: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="地址")
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()


class Customer(Base):
    __tablename__ = "customers"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_customers_tenant_code"),
        UniqueConstraint("tenant_id", "name", name="uq_customers_tenant_name"),
    )

    customer_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="客户名称")
    code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="客户编码")
    contact_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="联系人")
    contact_phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, comment="联系电话")
    email: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="邮箱")
    address: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="地址")
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()
    terminal_customers: Mapped[List["TerminalCustomer"]] = relationship(
        back_populates="customer",
        cascade="all, delete-orphan",
        order_by="TerminalCustomer.created_at",
    )


class TerminalCustomer(Base):
    __tablename__ = "terminal_customers"
    __table_args__ = (
        UniqueConstraint("tenant_id", "customer_id", "name", name="uq_terminal_customers_customer_name"),
    )

    terminal_customer_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    customer_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("customers.customer_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="终端客户名称")
    contact_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="联系人")
    contact_phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, comment="联系电话")
    address: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="地址")
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()
    customer: Mapped[Customer] = relationship(back_populates="terminal_customers")


class FinishedProduct(Base):
    __tablename__ = "finished_products"
    __table_args__ = (
        UniqueConstraint("tenant_id", "name", "spec", "color", name="uq_finished_products_tenant_name_spec_color"),
    )

    product_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="成品名称")
    size: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="尺寸")
    spec: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="规格")
    color: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="颜色")
    cover_board: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="备注/套板")
    trim: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="套线")
    lock_hole: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="锁孔")
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False, comment="状态")
    price: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True, comment="价格")
    quantity: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True, comment="数量")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()


class RawMaterial(Base):
    __tablename__ = "raw_materials"
    __table_args__ = (
        UniqueConstraint("tenant_id", "name", "spec", "unit", name="uq_raw_materials_tenant_name_spec_unit"),
    )

    material_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="原料名称")
    code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="物料编码")
    spec: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="规格/型号")
    unit: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, comment="计量单位")
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False, comment="状态")
    price: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True, comment="单价")
    quantity: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True, comment="库存数量")
    remark: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()


class MeasureUnit(Base):
    __tablename__ = "measure_units"
    __table_args__ = (
        UniqueConstraint("tenant_id", "name", name="uq_measure_units_tenant_name"),
        UniqueConstraint("tenant_id", "symbol", name="uq_measure_units_tenant_symbol"),
    )

    unit_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="计量单位名称")
    symbol: Mapped[str] = mapped_column(String(32), nullable=False, comment="符号")
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="说明")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()


class Warehouse(Base):
    __tablename__ = "warehouses"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_warehouses_tenant_code"),
        UniqueConstraint("tenant_id", "name", name="uq_warehouses_tenant_name"),
    )

    warehouse_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="仓库名称")
    code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="仓库编码")
    manager: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="负责人")
    phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, comment="联系电话")
    address: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="仓库地址")
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()


class FinanceAccount(Base):
    __tablename__ = "finance_accounts"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_finance_accounts_tenant_code"),
        UniqueConstraint("tenant_id", "name", name="uq_finance_accounts_tenant_name"),
    )

    account_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="账户名称")
    code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="账户编码")
    bank_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="开户行")
    account_number: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="账号")
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        UniqueConstraint("tenant_id", "order_number", name="uq_orders_tenant_order_number"),
    )

    order_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    customer_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("customers.customer_id", ondelete="CASCADE"))
    order_number: Mapped[str] = mapped_column(String(64), nullable=False, comment="订单编号")
    order_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, comment="下单时间")
    payment_method: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="付款方式")
    order_status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False, comment="订单状态")
    payment_status: Mapped[str] = mapped_column(String(32), default="unpaid", nullable=False, comment="付款状态")
    work_order: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="工单号")
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False, comment="订单总金额")
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False, comment="已付金额")
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()
    customer: Mapped[Customer] = relationship()
    items: Mapped[List["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderItem.created_at",
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    item_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("orders.order_id", ondelete="CASCADE"))
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    product_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="商品ID")
    product_name: Mapped[str] = mapped_column(String(255), nullable=False, comment="商品名称")
    color: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="颜色")
    size: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="尺寸")
    quantity: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True, comment="数量")
    price: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True, comment="单价")
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    custom_field1: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="自定义字段1")
    custom_field2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="自定义字段2")
    custom_field3: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="自定义字段3")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    order: Mapped[Order] = relationship(back_populates="items")
    tenant: Mapped[Tenant] = relationship()


class ProductionOrder(Base):
    __tablename__ = "production_orders"
    __table_args__ = (
        UniqueConstraint("tenant_id", "wo_number", name="uq_production_orders_tenant_wo_number"),
    )

    production_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    wo_number: Mapped[str] = mapped_column(String(64), nullable=False, comment="加工单号")
    status: Mapped[str] = mapped_column(String(32), default="in-progress", nullable=False, comment="状态")
    order_numbers: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False, comment="关联订单号")
    materials: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False, comment="物料需求")
    total_quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False, comment="总产量")
    customer_summary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="客户汇总")
    product_summary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="产品汇总")
    analysis: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="排产分析")
    personnel_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="负责人ID")
    personnel_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="负责人")
    scheduled_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, comment="计划开始")
    scheduled_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, comment="计划结束")
    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="进度")
    completed_pieces: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False, comment="完成数量")
    last_report_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, comment="最后反馈时间")
    progress_note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="进度备注")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()


class ProductionReceipt(Base):
    __tablename__ = "production_receipts"
    __table_args__ = (
        UniqueConstraint("tenant_id", "receipt_number", name="uq_production_receipts_tenant_receipt_number"),
    )

    receipt_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tenants.tenant_id", ondelete="CASCADE"))
    production_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("production_orders.production_id", ondelete="CASCADE")
    )
    receipt_number: Mapped[str] = mapped_column(String(64), nullable=False, comment="入库单号")
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False, comment="入库状态")
    total_quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False, comment="入库数量")
    product_summary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="产品汇总")
    receipt_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, comment="入库日期")
    notes: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="备注")
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, comment="确认入库时间")
    confirmed_by: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, comment="确认人")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    tenant: Mapped[Tenant] = relationship()
    production_order: Mapped[ProductionOrder] = relationship()


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    value: Mapped[str] = mapped_column(String(512), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
