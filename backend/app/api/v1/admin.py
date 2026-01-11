from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.db import get_async_session
from app.repositories.auth import TenantRepository, UserRepository
from app.schemas import (
    AdminPasswordUpdate,
    AdminTenantCreate,
    AdminTenantDetail,
    AdminTenantUpdate,
    AdminTenantUpdateResponse,
    AdminUserDetail,
)
from app.services.admin import AdminService
from app.utils.deps import get_super_admin_context

router = APIRouter(prefix="/admin", tags=["admin"])


def get_admin_service(session=Depends(get_async_session)) -> AdminService:
    """构建后台管理服务实例。"""
    user_repo = UserRepository(session)
    tenant_repo = TenantRepository(session)
    return AdminService(user_repo, tenant_repo, session)


@router.get("/tenants", response_model=list[AdminTenantDetail])
async def list_tenants(
    _: tuple = Depends(get_super_admin_context),
    service: AdminService = Depends(get_admin_service),
) -> list[AdminTenantDetail]:
    """超级管理员查询全部租户。"""
    return await service.list_tenants()


@router.post("/tenants", response_model=AdminTenantDetail, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    payload: AdminTenantCreate,
    context=Depends(get_super_admin_context),
    service: AdminService = Depends(get_admin_service),
) -> AdminTenantDetail:
    """创建租户并分配初始管理员。"""
    actor, _, _ = context
    result = await service.create_company_with_admin(actor, payload)
    await service.session.commit()
    return result


@router.patch("/tenants/{tenant_id}", response_model=AdminTenantUpdateResponse)
async def update_tenant(
    tenant_id: UUID,
    payload: AdminTenantUpdate,
    context=Depends(get_super_admin_context),
    service: AdminService = Depends(get_admin_service),
) -> AdminTenantUpdateResponse:
    """更新指定租户的信息。"""
    actor, _, _ = context
    result = await service.update_tenant(actor, tenant_id, payload)
    await service.session.commit()
    return result


@router.get("/users", response_model=list[AdminUserDetail])
async def list_users(
    _: tuple = Depends(get_super_admin_context),
    service: AdminService = Depends(get_admin_service),
) -> list[AdminUserDetail]:
    """超级管理员查看所有用户。"""
    return await service.list_all_users()


@router.patch("/users/{user_id}/password", status_code=status.HTTP_204_NO_CONTENT)
async def update_user_password(
    user_id: UUID,
    payload: AdminPasswordUpdate,
    context=Depends(get_super_admin_context),
    service: AdminService = Depends(get_admin_service),
) -> None:
    """重置指定用户的密码。"""
    actor, _, _ = context
    await service.update_user_password(actor, user_id, payload)
    await service.session.commit()
