from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.auth import TenantRepository, UserRepository
from app.schemas import SubAccountCreate, SubAccountResponse
from app.services.logging import LogRecord, TenantLogManager
from app.utils import errors
from app.utils.security import hash_password


class AccountService:
    """Manage sub accounts within a tenant."""

    def __init__(self, user_repo: UserRepository, tenant_repo: TenantRepository, session: AsyncSession) -> None:
        self.user_repo = user_repo
        self.tenant_repo = tenant_repo
        self.session = session

    async def list_accounts(self, tenant_id: UUID) -> list[SubAccountResponse]:
        users = await self.user_repo.list_by_tenant(tenant_id)
        return [
            SubAccountResponse(
                user_id=str(user.user_id),
                email=user.email,
                username=user.username,
                phone=user.phone,
                role=user.role,
                created_at=user.created_at,
            )
            for user in users
        ]

    async def create_account(self, tenant_id: UUID, tenant_code: str, actor_user, payload: SubAccountCreate) -> SubAccountResponse:
        if await self.user_repo.get_by_email(payload.email):
            errors.conflict("邮箱已存在", "Email already in use")
        if await self.user_repo.get_by_username(payload.username):
            errors.conflict("用户名已存在", "Username already in use")
        if payload.phone and await self.user_repo.get_by_phone(payload.phone):
            errors.conflict("手机号已存在", "Phone already in use")

        user = await self.user_repo.create(
            email=payload.email,
            username=payload.username,
            phone=payload.phone,
            hashed_password=hash_password(payload.password),
            role="user",
        )
        await self.tenant_repo.bind_user(tenant_id, user.user_id)
        await self.session.flush()

        log_manager = TenantLogManager(self.session)
        await log_manager.log(
            tenant_code,
            LogRecord(
                action="sub_account_created",
                actor_id=str(actor_user.user_id),
                actor_name=actor_user.username,
                detail={
                    "sub_account_id": str(user.user_id),
                    "sub_account_email": user.email,
                    "sub_account_username": user.username,
                },
            ),
        )

        return SubAccountResponse(
            user_id=str(user.user_id),
            email=user.email,
            username=user.username,
            phone=user.phone,
            role=user.role,
            created_at=user.created_at,
        )

    async def delete_account(self, tenant_id: UUID, tenant_code: str, target_user_id: UUID, actor_user) -> None:
        if target_user_id == actor_user.user_id:
            errors.bad_request("不可删除当前账号", "Cannot delete current user")

        user = await self.user_repo.get_by_id(target_user_id)
        if not user:
            errors.not_found("用户不存在", "User not found")

        if user.role != "user":
            errors.forbidden("仅可删除普通子账号", "Cannot delete privileged account")

        if not await self.tenant_repo.is_user_bound(tenant_id, user.user_id):
            errors.forbidden("账号不属于当前公司", "User not linked to tenant")

        await self.tenant_repo.remove_user_link(tenant_id, user.user_id)
        await self.user_repo.delete(user)

        log_manager = TenantLogManager(self.session)
        await log_manager.log(
            tenant_code,
            LogRecord(
                action="sub_account_deleted",
                actor_id=str(actor_user.user_id),
                actor_name=actor_user.username,
                detail={
                    "sub_account_id": str(user.user_id),
                    "sub_account_email": user.email,
                    "sub_account_username": user.username,
                },
            ),
        )
