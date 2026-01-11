from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.repositories.system_settings import SystemSettingsRepository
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
    TokenConfigResponse,
    TokenConfigUpdate,
)
from app.services.basic_settings import BasicSettingsService
from app.services.system_settings import SystemSettingsService
from app.utils.deps import get_current_context, get_super_admin_context

router = APIRouter(prefix="/settings", tags=["settings"])


def get_basic_settings_service(session: AsyncSession = Depends(get_async_session)) -> BasicSettingsService:
    """构建基础资料服务。"""
    return BasicSettingsService(session)


def get_system_settings_service(session: AsyncSession = Depends(get_async_session)) -> SystemSettingsService:
    """?????????"""
    return SystemSettingsService(SystemSettingsRepository(session))


@router.get("/token-config", response_model=TokenConfigResponse)
async def read_token_config(
    context=Depends(get_super_admin_context),
    service: SystemSettingsService = Depends(get_system_settings_service),
) -> TokenConfigResponse:
    """获取令牌有效期配置（仅超级管理员）。"""
    return await service.get_token_config()


@router.put("/token-config", response_model=TokenConfigResponse)
async def update_token_config(
    payload: TokenConfigUpdate,
    context=Depends(get_super_admin_context),
    service: SystemSettingsService = Depends(get_system_settings_service),
) -> TokenConfigResponse:
    """更新令牌有效期配置（仅超级管理员）。"""
    return await service.update_token_config(payload)


@router.get("/suppliers", response_model=list[SupplierResponse])
async def list_suppliers(
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> list[SupplierResponse]:
    """获取当前租户的供应商列表。"""
    user, tenant, _ = context
    return await service.list_suppliers(tenant.tenant_id)


@router.post("/suppliers", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
async def create_supplier(
    payload: SupplierCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> SupplierResponse:
    """创建新的供应商。"""
    user, tenant, _ = context
    result = await service.create_supplier(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/suppliers/{supplier_id}", response_model=SupplierResponse)
async def update_supplier(
    supplier_id: UUID,
    payload: SupplierUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> SupplierResponse:
    """更新指定的供应商信息。"""
    user, tenant, _ = context
    result = await service.update_supplier(tenant, user, supplier_id, payload)
    await service.session.commit()
    return result


@router.delete("/suppliers/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_supplier(
    supplier_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除指定的供应商。"""
    user, tenant, _ = context
    await service.delete_supplier(tenant, user, supplier_id)
    await service.session.commit()


@router.get("/finished-products", response_model=PaginatedFinishedProductResponse)
async def list_finished_products(
    keyword: str | None = Query(default=None, description="关键字模糊搜索"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> PaginatedFinishedProductResponse:
    """获取成品库存（分页）"""
    user, tenant, _ = context
    return await service.list_finished_products(tenant.tenant_id, keyword, page, page_size)


@router.post("/finished-products", response_model=FinishedProductResponse, status_code=status.HTTP_201_CREATED)
async def create_finished_product(
    payload: FinishedProductCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> FinishedProductResponse:
    """创建新的成品。"""
    user, tenant, _ = context
    result = await service.create_finished_product(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/finished-products/{product_id}", response_model=FinishedProductResponse)
async def update_finished_product(
    product_id: UUID,
    payload: FinishedProductUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> FinishedProductResponse:
    """更新成品信息。"""
    user, tenant, _ = context
    result = await service.update_finished_product(tenant, user, product_id, payload)
    await service.session.commit()
    return result


@router.delete("/finished-products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_finished_product(
    product_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除成品。"""
    user, tenant, _ = context
    await service.delete_finished_product(tenant, user, product_id)
    await service.session.commit()


@router.get("/raw-materials", response_model=PaginatedRawMaterialResponse)
async def list_raw_materials(
    keyword: str | None = Query(default=None, description="关键字模糊搜索"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> PaginatedRawMaterialResponse:
    """获取原料库存（分页）"""
    user, tenant, _ = context
    return await service.list_raw_materials(tenant.tenant_id, keyword, page, page_size)


@router.post("/raw-materials", response_model=RawMaterialResponse, status_code=status.HTTP_201_CREATED)
async def create_raw_material(
    payload: RawMaterialCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> RawMaterialResponse:
    """创建新的原料。"""
    user, tenant, _ = context
    result = await service.create_raw_material(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/raw-materials/{material_id}", response_model=RawMaterialResponse)
async def update_raw_material(
    material_id: UUID,
    payload: RawMaterialUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> RawMaterialResponse:
    """更新原料信息。"""
    user, tenant, _ = context
    result = await service.update_raw_material(tenant, user, material_id, payload)
    await service.session.commit()
    return result


@router.delete("/raw-materials/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_raw_material(
    material_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除原料。"""
    user, tenant, _ = context
    await service.delete_raw_material(tenant, user, material_id)
    await service.session.commit()


@router.get("/customers", response_model=list[CustomerResponse])
async def list_customers(
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> list[CustomerResponse]:
    """获取当前租户的客户列表。"""
    user, tenant, _ = context
    return await service.list_customers(tenant.tenant_id)


@router.post("/customers", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_customer(
    payload: CustomerCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> CustomerResponse:
    """创建新的客户。"""
    user, tenant, _ = context
    result = await service.create_customer(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/customers/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: UUID,
    payload: CustomerUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> CustomerResponse:
    """更新指定的客户信息。"""
    user, tenant, _ = context
    result = await service.update_customer(tenant, user, customer_id, payload)
    await service.session.commit()
    return result


@router.delete("/customers/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_customer(
    customer_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除指定的客户。"""
    user, tenant, _ = context
    await service.delete_customer(tenant, user, customer_id)
    await service.session.commit()


@router.get("/terminal-customers", response_model=list[TerminalCustomerResponse])
async def list_terminal_customers(
    customer_id: UUID | None = None,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> list[TerminalCustomerResponse]:
    """获取终端客户列表，可按客户过滤。"""
    user, tenant, _ = context
    return await service.list_terminal_customers(tenant.tenant_id, customer_id)


@router.post("/terminal-customers", response_model=TerminalCustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_terminal_customer(
    payload: TerminalCustomerCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> TerminalCustomerResponse:
    """创建终端客户。"""
    user, tenant, _ = context
    result = await service.create_terminal_customer(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/terminal-customers/{terminal_customer_id}", response_model=TerminalCustomerResponse)
async def update_terminal_customer(
    terminal_customer_id: UUID,
    payload: TerminalCustomerUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> TerminalCustomerResponse:
    """更新终端客户。"""
    user, tenant, _ = context
    result = await service.update_terminal_customer(tenant, user, terminal_customer_id, payload)
    await service.session.commit()
    return result


@router.delete("/terminal-customers/{terminal_customer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_terminal_customer(
    terminal_customer_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除终端客户。"""
    user, tenant, _ = context
    await service.delete_terminal_customer(tenant, user, terminal_customer_id)
    await service.session.commit()


@router.get("/units", response_model=list[MeasureUnitResponse])
async def list_units(
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> list[MeasureUnitResponse]:
    """获取当前租户的计量单位列表。"""
    user, tenant, _ = context
    return await service.list_units(tenant.tenant_id)


@router.post("/units", response_model=MeasureUnitResponse, status_code=status.HTTP_201_CREATED)
async def create_unit(
    payload: MeasureUnitCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> MeasureUnitResponse:
    """创建新的计量单位。"""
    user, tenant, _ = context
    result = await service.create_unit(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/units/{unit_id}", response_model=MeasureUnitResponse)
async def update_unit(
    unit_id: UUID,
    payload: MeasureUnitUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> MeasureUnitResponse:
    """更新指定的计量单位。"""
    user, tenant, _ = context
    result = await service.update_unit(tenant, user, unit_id, payload)
    await service.session.commit()
    return result


@router.delete("/units/{unit_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_unit(
    unit_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除指定的计量单位。"""
    user, tenant, _ = context
    await service.delete_unit(tenant, user, unit_id)
    await service.session.commit()


@router.get("/warehouses", response_model=list[WarehouseResponse])
async def list_warehouses(
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> list[WarehouseResponse]:
    """获取当前租户的仓库列表。"""
    user, tenant, _ = context
    return await service.list_warehouses(tenant.tenant_id)


@router.post("/warehouses", response_model=WarehouseResponse, status_code=status.HTTP_201_CREATED)
async def create_warehouse(
    payload: WarehouseCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> WarehouseResponse:
    """创建新的仓库。"""
    user, tenant, _ = context
    result = await service.create_warehouse(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/warehouses/{warehouse_id}", response_model=WarehouseResponse)
async def update_warehouse(
    warehouse_id: UUID,
    payload: WarehouseUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> WarehouseResponse:
    """更新指定的仓库信息。"""
    user, tenant, _ = context
    result = await service.update_warehouse(tenant, user, warehouse_id, payload)
    await service.session.commit()
    return result


@router.delete("/warehouses/{warehouse_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_warehouse(
    warehouse_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除指定的仓库。"""
    user, tenant, _ = context
    await service.delete_warehouse(tenant, user, warehouse_id)
    await service.session.commit()


@router.get("/accounts", response_model=list[FinanceAccountResponse])
async def list_finance_accounts(
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> list[FinanceAccountResponse]:
    """获取当前租户的资金账户列表。"""
    user, tenant, _ = context
    return await service.list_accounts(tenant.tenant_id)


@router.post("/accounts", response_model=FinanceAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_finance_account(
    payload: FinanceAccountCreate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> FinanceAccountResponse:
    """创建新的资金账户。"""
    user, tenant, _ = context
    result = await service.create_account(tenant, user, payload)
    await service.session.commit()
    return result


@router.put("/accounts/{account_id}", response_model=FinanceAccountResponse)
async def update_finance_account(
    account_id: UUID,
    payload: FinanceAccountUpdate,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> FinanceAccountResponse:
    """更新指定的资金账户。"""
    user, tenant, _ = context
    result = await service.update_account(tenant, user, account_id, payload)
    await service.session.commit()
    return result


@router.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_finance_account(
    account_id: UUID,
    context=Depends(get_current_context),
    service: BasicSettingsService = Depends(get_basic_settings_service),
) -> None:
    """删除指定的资金账户。"""
    user, tenant, _ = context
    await service.delete_account(tenant, user, account_id)
    await service.session.commit()
