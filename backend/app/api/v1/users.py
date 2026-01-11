from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.repositories.auth import TenantRepository, UserRepository
from app.schemas import AuditLogResponse, MenuItem, SubAccountCreate, SubAccountResponse
from app.services.account import AccountService
from app.services.logging import TenantLogManager
from app.services.menu import MenuService
from app.utils import errors
from app.utils.deps import get_current_context

router = APIRouter(prefix="/users", tags=["用户"])


def get_account_service(session: AsyncSession = Depends(get_async_session)) -> AccountService:
    """构建账户管理服务。"""
    return AccountService(UserRepository(session), TenantRepository(session), session)


@router.get("/me/menus", response_model=list[MenuItem])
async def get_my_menus(context=Depends(get_current_context)) -> list[MenuItem]:
    """获取当前用户可访问的菜单列表。"""
    user, _, _ = context
    return MenuService.get_menus_for_role(user.role)


@router.get("/me/accounts", response_model=list[SubAccountResponse])
async def list_my_accounts(
    context=Depends(get_current_context),
    service: AccountService = Depends(get_account_service),
) -> list[SubAccountResponse]:
    """查询当前租户下的全部子账户。"""
    user, tenant, _ = context
    if user.role not in {"company_admin", "super_admin"}:
        errors.forbidden("仅限公司管理员操作子账户", "Insufficient permissions")
    return await service.list_accounts(tenant.tenant_id)


@router.post("/me/accounts", response_model=SubAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_sub_account(
    payload: SubAccountCreate,
    context=Depends(get_current_context),
    service: AccountService = Depends(get_account_service),
) -> SubAccountResponse:
    """为当前租户创建新的子账户。"""
    user, tenant, _ = context
    if user.role not in {"company_admin", "super_admin"}:
        errors.forbidden("仅限公司管理员操作子账户", "Insufficient permissions")
    result = await service.create_account(tenant.tenant_id, tenant.code, user, payload)
    await service.session.commit()
    return result


@router.delete("/me/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sub_account(
    account_id: UUID,
    context=Depends(get_current_context),
    service: AccountService = Depends(get_account_service),
) -> None:
    """删除指定的子账户。"""
    user, tenant, _ = context
    if user.role not in {"company_admin", "super_admin"}:
        errors.forbidden("仅限公司管理员操作子账户", "Insufficient permissions")
    await service.delete_account(tenant.tenant_id, tenant.code, account_id, user)
    await service.session.commit()


@router.get("/me/logs", response_model=list[AuditLogResponse])
async def list_my_logs(
    limit: int = 100,
    offset: int = 0,
    context=Depends(get_current_context),
    session: AsyncSession = Depends(get_async_session),
) -> list[AuditLogResponse]:
    """分页获取当前租户的审计日志。"""
    user, tenant, _ = context
    if user.role not in {"company_admin", "super_admin"}:
        errors.forbidden("仅限公司管理员查看日志", "Insufficient permissions")
    log_manager = TenantLogManager(session)
    logs = await log_manager.fetch_logs(tenant.code, limit=min(max(limit, 1), 500), offset=max(offset, 0))
    return [
        AuditLogResponse(
            id=entry["id"],
            occurred_at=entry["occurred_at"],
            actor_id=str(entry["actor_id"]) if entry["actor_id"] else None,
            actor_name=entry["actor_name"],
            action=entry["action"],
            detail=entry["detail"],
        )
        for entry in logs
    ]
