from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class SupplierBase(BaseModel):
    name: str = Field(..., max_length=128, description="供应商名称")
    code: Optional[str] = Field(None, max_length=64, description="供应商编码")
    contact_name: Optional[str] = Field(None, max_length=128, description="联系人")
    contact_phone: Optional[str] = Field(None, max_length=32, description="联系电话")
    email: Optional[str] = Field(None, max_length=128, description="邮箱")
    address: Optional[str] = Field(None, max_length=255, description="地址")
    note: Optional[str] = Field(None, max_length=255, description="备注")


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(SupplierBase):
    pass


class SupplierResponse(SupplierBase):
    supplier_id: str
    created_at: datetime
    updated_at: datetime


class CustomerBase(BaseModel):
    name: str = Field(..., max_length=128, description="客户名称")
    code: Optional[str] = Field(None, max_length=64, description="客户编码")
    contact_name: Optional[str] = Field(None, max_length=128, description="联系人")
    contact_phone: Optional[str] = Field(None, max_length=32, description="联系电话")
    email: Optional[str] = Field(None, max_length=128, description="邮箱")
    address: Optional[str] = Field(None, max_length=255, description="地址")
    note: Optional[str] = Field(None, max_length=255, description="备注")


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    customer_id: str
    created_at: datetime
    updated_at: datetime


class TerminalCustomerBase(BaseModel):
    name: str = Field(..., max_length=128, description="终端客户名称")
    contact_name: Optional[str] = Field(None, max_length=128, description="联系人")
    contact_phone: Optional[str] = Field(None, max_length=32, description="联系电话")
    address: Optional[str] = Field(None, max_length=255, description="地址")
    note: Optional[str] = Field(None, max_length=255, description="备注")


class TerminalCustomerCreate(TerminalCustomerBase):
    customer_id: UUID = Field(..., description="所属客户 ID")


class TerminalCustomerUpdate(TerminalCustomerBase):
    customer_id: Optional[UUID] = Field(None, description="所属客户 ID")


class TerminalCustomerResponse(TerminalCustomerBase):
    terminal_customer_id: str
    customer_id: str
    created_at: datetime
    updated_at: datetime


class FinishedProductBase(BaseModel):
    name: str = Field(..., max_length=128, description="成品名称")
    size: Optional[str] = Field(None, max_length=64, description="尺寸")
    spec: Optional[str] = Field(None, max_length=128, description="规格")
    color: Optional[str] = Field(None, max_length=64, description="颜色")
    cover_board: Optional[str] = Field(None, max_length=128, description="备注/套板")
    trim: Optional[str] = Field(None, max_length=128, description="套线")
    lock_hole: Optional[str] = Field(None, max_length=128, description="锁孔")
    status: Optional[str] = Field("ACTIVE", max_length=32, description="成品状态")
    price: Optional[Decimal] = Field(None, description="价格")
    quantity: Optional[Decimal] = Field(None, description="数量")


class FinishedProductCreate(FinishedProductBase):
    pass


class FinishedProductUpdate(FinishedProductBase):
    pass


class FinishedProductResponse(FinishedProductBase):
    product_id: str
    created_at: datetime
    updated_at: datetime


class PaginatedFinishedProductResponse(BaseModel):
    items: list[FinishedProductResponse]
    total: int
    page: int
    page_size: int


class RawMaterialBase(BaseModel):
    name: str = Field(..., max_length=128, description="原料名称")
    code: Optional[str] = Field(None, max_length=64, description="物料编码")
    spec: Optional[str] = Field(None, max_length=128, description="规格/型号")
    unit: Optional[str] = Field(None, max_length=32, description="计量单位")
    status: Optional[str] = Field("ACTIVE", max_length=32, description="状态")
    price: Optional[Decimal] = Field(None, description="单价")
    quantity: Optional[Decimal] = Field(None, description="库存数量")
    remark: Optional[str] = Field(None, max_length=255, description="备注")


class RawMaterialCreate(RawMaterialBase):
    pass


class RawMaterialUpdate(RawMaterialBase):
    pass


class RawMaterialResponse(RawMaterialBase):
    material_id: str
    created_at: datetime
    updated_at: datetime


class PaginatedRawMaterialResponse(BaseModel):
    items: list[RawMaterialResponse]
    total: int
    page: int
    page_size: int


class MeasureUnitBase(BaseModel):
    name: str = Field(..., max_length=64, description="单位名称")
    symbol: str = Field(..., max_length=32, description="单位符号")
    description: Optional[str] = Field(None, max_length=255, description="描述")


class MeasureUnitCreate(MeasureUnitBase):
    pass


class MeasureUnitUpdate(MeasureUnitBase):
    pass


class MeasureUnitResponse(MeasureUnitBase):
    unit_id: str
    created_at: datetime
    updated_at: datetime


class WarehouseBase(BaseModel):
    name: str = Field(..., max_length=128, description="仓库名称")
    code: Optional[str] = Field(None, max_length=64, description="仓库编码")
    manager: Optional[str] = Field(None, max_length=128, description="负责人")
    phone: Optional[str] = Field(None, max_length=32, description="联系电话")
    address: Optional[str] = Field(None, max_length=255, description="地址")
    note: Optional[str] = Field(None, max_length=255, description="备注")


class WarehouseCreate(WarehouseBase):
    pass


class WarehouseUpdate(WarehouseBase):
    pass


class WarehouseResponse(WarehouseBase):
    warehouse_id: str
    created_at: datetime
    updated_at: datetime


class FinanceAccountBase(BaseModel):
    name: str = Field(..., max_length=128, description="账户名称")
    code: Optional[str] = Field(None, max_length=64, description="账户编码")
    bank_name: Optional[str] = Field(None, max_length=128, description="开户行")
    account_number: Optional[str] = Field(None, max_length=128, description="账号")
    note: Optional[str] = Field(None, max_length=255, description="备注")


class FinanceAccountCreate(FinanceAccountBase):
    pass


class FinanceAccountUpdate(FinanceAccountBase):
    pass


class FinanceAccountResponse(FinanceAccountBase):
    account_id: str
    created_at: datetime
    updated_at: datetime
