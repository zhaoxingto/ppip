from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.repositories.auth import TenantRepository, UserRepository
from app.repositories.token import TokenRepository
from app.repositories.system_settings import SystemSettingsRepository
from app.schemas import (
    AuthResponse,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    TenantCreate,
    TenantResponse,
)
from app.services.auth import AuthService
from app.services.system_settings import SystemSettingsService
from app.utils.deps import get_current_context, get_current_subject

router = APIRouter(prefix="/auth", tags=["auth"], responses={401: {"description": "unauthorized"}})


def get_auth_service(session: AsyncSession) -> AuthService:
    """构建认证服务实例。"""
    system_service = SystemSettingsService(SystemSettingsRepository(session))
    return AuthService(
        UserRepository(session),
        TenantRepository(session),
        TokenRepository(session),
        system_service,
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    session: AsyncSession = Depends(get_async_session),
) -> AuthResponse:
    """注册公司或个人用户并返回初始令牌。"""
    service = get_auth_service(session)
    result = await service.register(payload)
    await session.commit()
    return result


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    session: AsyncSession = Depends(get_async_session),
) -> AuthResponse:
    """校验凭证并签发访问令牌。"""
    service = get_auth_service(session)
    result = await service.login(payload)
    await session.commit()
    return result


@router.post("/refresh", response_model=AuthResponse)
async def refresh_token(
    payload: RefreshRequest,
    session: AsyncSession = Depends(get_async_session),
) -> AuthResponse:
    """使用刷新令牌换取新的令牌对。"""
    service = get_auth_service(session)
    result = await service.refresh(payload.refresh_token)
    await session.commit()
    return result


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    payload: LogoutRequest,
    subject=Depends(get_current_subject),
    session: AsyncSession = Depends(get_async_session),
) -> None:
    """注销当前访问令牌并作废刷新令牌。"""
    _payload, access_token = subject
    service = get_auth_service(session)
    await service.logout(access_token, payload.refresh_token)
    await session.commit()


@router.post("/tenants", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    payload: TenantCreate,
    context=Depends(get_current_context),
    session: AsyncSession = Depends(get_async_session),
) -> TenantResponse:
    """为当前用户创建新的租户。"""
    user, _, _ = context
    service = get_auth_service(session)
    result = await service.create_tenant_for_user(str(user.user_id), payload)
    await session.commit()
    return result


@router.get("/me")
async def read_current_user(
    context=Depends(get_current_context),
) -> dict[str, str | None]:
    """返回当前用户及租户的基础信息。"""
    user, tenant, _ = context
    return {
        "user_id": str(user.user_id),
        "email": user.email,
        "username": user.username,
        "role": user.role,
        "tenant_id": str(tenant.tenant_id),
        "tenant_code": tenant.code,
        "tenant_name": tenant.name,
        "tenant_expires_at": tenant.expires_at.isoformat() if tenant.expires_at else None,
    }

