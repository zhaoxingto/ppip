from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.repositories.auth import TenantRepository, UserRepository
from app.repositories.token import TokenRepository
from app.schemas import TokenPayload
from app.utils import errors
from app.utils.security import decode_token


async def get_current_subject(
    authorization: str = Header(..., description="Bearer Token"),
) -> tuple[TokenPayload, str]:
    """解析 Authorization 头，返回 token payload 及原始 token。"""
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        errors.unauthorized("认证头格式错误", "Invalid authorization header")

    payload_data = decode_token(token)
    if not payload_data:
        errors.unauthorized("令牌无效或已过期", "Token expired or invalid")

    try:
        payload = TokenPayload(**payload_data)
    except ValueError as exc:  # noqa: F841
        errors.unauthorized("令牌载荷不合法", "Invalid token payload")
    if payload.token_type != "access":
        errors.unauthorized("请使用访问令牌", "Access token required")
    return payload, token


async def get_current_context(
    subject: tuple[TokenPayload, str] = Depends(get_current_subject),
    session: AsyncSession = Depends(get_async_session),
):
    """根据 Token 信息加载用户与租户，并执行校验。"""
    payload, _ = subject
    user_repo = UserRepository(session)
    tenant_repo = TenantRepository(session)
    token_repo = TokenRepository(session)

    user = await user_repo.get_by_id(UUID(payload.sub))
    if not user:
        errors.unauthorized("用户不存在", "User not found")

    tenant = await tenant_repo.get_by_id(UUID(payload.tenant_id))
    if not tenant:
        errors.unauthorized("租户不存在", "Tenant not found")

    if not await tenant_repo.is_user_bound(tenant.tenant_id, user.user_id):
        errors.forbidden("用户未绑定该公司", "User not linked to tenant")

    if tenant.expires_at:
        tenant_expires_at = tenant.expires_at
        if tenant_expires_at.tzinfo is None or tenant_expires_at.tzinfo.utcoffset(tenant_expires_at) is None:
            tenant_expires_at = tenant_expires_at.replace(tzinfo=timezone.utc)
        if tenant_expires_at <= datetime.now(timezone.utc):
            errors.tenant_expired(tenant.name, tenant_expires_at.astimezone(timezone.utc).isoformat())

    if await token_repo.is_revoked(payload.jti):
        errors.unauthorized("令牌已失效，请重新登录", "Token revoked")

    await token_repo.purge_expired(datetime.now(timezone.utc))
    return user, tenant, payload


async def get_super_admin_context(
    context=Depends(get_current_context),
):
    """限制超级管理员访问。"""
    user, tenant, payload = context
    if user.role != "super_admin":
        errors.forbidden("仅超级管理员可访问", "Super admin only")
    return user, tenant, payload

