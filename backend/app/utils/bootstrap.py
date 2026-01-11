from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.repositories.auth import TenantRepository, UserRepository
from app.utils.security import hash_password, verify_password


async def ensure_super_admin(session: AsyncSession) -> None:
    """Ensure default super admin user and tenant exist."""
    settings = get_settings()
    user_repo = UserRepository(session)
    tenant_repo = TenantRepository(session)

    super_admin = await user_repo.get_by_email(settings.super_admin_email)
    tenant = await tenant_repo.get_by_code(settings.super_admin_tenant_code)

    if tenant is None:
        tenant = await tenant_repo.create(
            name=settings.super_admin_tenant_name,
            code=settings.super_admin_tenant_code,
        )

    if super_admin is None:
        super_admin = await user_repo.create(
            email=settings.super_admin_email,
            username=settings.super_admin_username,
            phone=settings.super_admin_phone,
            hashed_password=hash_password(settings.super_admin_password),
            role="super_admin",
        )
    else:
        if not verify_password(settings.super_admin_password, super_admin.hashed_password):
            super_admin.hashed_password = hash_password(settings.super_admin_password)
        if super_admin.role != "super_admin":
            super_admin.role = "super_admin"

    if not await tenant_repo.is_user_bound(tenant.tenant_id, super_admin.user_id):
        await tenant_repo.bind_user(tenant.tenant_id, super_admin.user_id)
