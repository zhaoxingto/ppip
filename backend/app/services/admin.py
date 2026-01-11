from __future__ import annotations

from datetime import datetime, timezone
from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.auth import TenantRepository, UserRepository
from app.schemas import (
    AdminPasswordUpdate,
    AdminTenantCreate,
    AdminTenantDetail,
    AdminTenantUpdate,
    AdminTenantUpdateResponse,
    AdminTenantUser,
    AdminUserDetail,
)
from app.services.logging import LogRecord, TenantLogManager
from app.utils import errors
from app.utils.code_generator import generate_company_code
from app.utils.security import hash_password


class AdminService:
    """Super admin oriented operations for managing tenants and accounts."""

    def __init__(self, user_repo: UserRepository, tenant_repo: TenantRepository, session: AsyncSession) -> None:
        self.user_repo = user_repo
        self.tenant_repo = tenant_repo
        self.session = session
        self.log_manager = TenantLogManager(session)

    async def list_tenants(self) -> List[AdminTenantDetail]:
        tenants = await self.tenant_repo.list_with_users()
        details: List[AdminTenantDetail] = []
        for tenant in tenants:
            users = [
                AdminTenantUser(
                    user_id=str(link.user.user_id),
                    email=link.user.email,
                    username=link.user.username,
                    role=link.user.role,
                    phone=link.user.phone,
                    created_at=link.user.created_at,
                    last_login_at=link.user.last_login_at,
                )
                for link in tenant.users
            ]
            details.append(
                AdminTenantDetail(
                    tenant_id=str(tenant.tenant_id),
                    name=tenant.name,
                    code=tenant.code,
                    status=tenant.status,
                    created_at=tenant.created_at,
                    updated_at=tenant.updated_at,
                    expires_at=tenant.expires_at,
                    users=users,
                )
            )
        return details

    async def create_company_with_admin(self, actor, payload: AdminTenantCreate) -> AdminTenantDetail:
        if await self.user_repo.get_by_email(payload.admin_email):
            errors.conflict("管理员邮箱已存在", "Admin email already in use")

        code = payload.code or await generate_company_code(self.tenant_repo)
        if await self.tenant_repo.get_by_code(code):
            errors.conflict("公司编码已存在", "Company code already exists")

        tenant = await self.tenant_repo.create(name=payload.name, code=code, expires_at=payload.expires_at)
        admin_user = await self.user_repo.create(
            email=payload.admin_email,
            username=payload.admin_username,
            phone=payload.admin_phone,
            hashed_password=hash_password(payload.admin_password),
            role="company_admin",
        )
        await self.tenant_repo.bind_user(tenant.tenant_id, admin_user.user_id)
        await self.session.flush()

        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="tenant_created",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail={
                    "tenant_id": str(tenant.tenant_id),
                    "tenant_name": tenant.name,
                    "admin_user_id": str(admin_user.user_id),
                    "admin_username": admin_user.username,
                },
            ),
        )

        return AdminTenantDetail(
            tenant_id=str(tenant.tenant_id),
            name=tenant.name,
            code=tenant.code,
            status=tenant.status,
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
            expires_at=tenant.expires_at,
            users=[
                AdminTenantUser(
                    user_id=str(admin_user.user_id),
                    email=admin_user.email,
                    username=admin_user.username,
                    role=admin_user.role,
                    phone=admin_user.phone,
                    created_at=admin_user.created_at,
                    last_login_at=admin_user.last_login_at,
                )
            ],
        )

    async def update_tenant(self, actor, tenant_id: UUID, payload: AdminTenantUpdate) -> AdminTenantUpdateResponse:
        tenant = await self.tenant_repo.get_by_id(tenant_id)
        if not tenant:
            errors.not_found("租户不存在", "Tenant not found")

        data = payload.model_dump(exclude_unset=True)

        if "expires_at" in data:
            expires_at = data["expires_at"]
            if expires_at is not None:
                self._validate_expiration(expires_at)
            await self.tenant_repo.update_expires_at(tenant, expires_at)

        if "status" in data and data["status"]:
            tenant.status = data["status"]
            await self.session.flush()

        await self.log_manager.log(
            tenant.code,
            LogRecord(
                action="tenant_updated",
                actor_id=str(actor.user_id),
                actor_name=actor.username,
                detail=data,
            ),
        )

        return AdminTenantUpdateResponse(
            tenant_id=str(tenant.tenant_id),
            expires_at=tenant.expires_at,
            status=tenant.status,
        )

    async def list_all_users(self) -> List[AdminUserDetail]:
        tenants = await self.tenant_repo.list_with_users()
        records: List[AdminUserDetail] = []
        for tenant in tenants:
            for link in tenant.users:
                user = link.user
                records.append(
                    AdminUserDetail(
                        user_id=str(user.user_id),
                        email=user.email,
                        username=user.username,
                        phone=user.phone,
                        role=user.role,
                        tenant_id=str(tenant.tenant_id),
                        tenant_name=tenant.name,
                        tenant_code=tenant.code,
                        last_login_at=user.last_login_at,
                        created_at=user.created_at,
                    )
                )
        return records

    async def update_user_password(self, actor, user_id: UUID, payload: AdminPasswordUpdate) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            errors.not_found("用户不存在", "User not found")
        user.hashed_password = hash_password(payload.new_password)
        await self.session.flush()

        tenant = await self.tenant_repo.get_first_by_user(user.user_id)
        if tenant:
            await self.log_manager.log(
                tenant.code,
                LogRecord(
                    action="user_password_updated",
                    actor_id=str(actor.user_id),
                    actor_name=actor.username,
                    detail={
                        "target_user_id": str(user.user_id),
                        "target_username": user.username,
                    },
                ),
            )

    @staticmethod
    def _validate_expiration(expires_at: datetime) -> None:
        if expires_at <= datetime.now(timezone.utc):
            errors.bad_request("截止时间必须晚于当前时间", "Expiration must be in the future")
