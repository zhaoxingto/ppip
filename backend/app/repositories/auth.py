from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Tenant, TenantUser, User


class UserRepository:
    """User data access layer."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        stmt = select(User).where(User.username == username)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_phone(self, phone: str) -> Optional[User]:
        stmt = select(User).where(User.phone == phone)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        stmt = select(User).where(User.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        *,
        email: str,
        username: str,
        phone: str | None,
        hashed_password: str,
        role: str = "user",
    ) -> User:
        user = User(email=email, username=username, phone=phone, hashed_password=hashed_password, role=role)
        self.session.add(user)
        await self.session.flush()
        return user

    async def list_by_tenant(self, tenant_id: UUID) -> List[User]:
        stmt = (
            select(User)
            .join(TenantUser, TenantUser.user_id == User.user_id)
            .where(TenantUser.tenant_id == tenant_id)
            .order_by(User.created_at)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all())

    async def delete(self, user: User) -> None:
        await self.session.delete(user)
        await self.session.flush()


class TenantRepository:
    """Tenant data access layer."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, name: str, code: str, *, expires_at: datetime | None = None) -> Tenant:
        tenant = Tenant(name=name, code=code, expires_at=expires_at)
        self.session.add(tenant)
        await self.session.flush()
        return tenant

    async def bind_user(self, tenant_id: UUID, user_id: UUID) -> TenantUser:
        link = TenantUser(tenant_id=tenant_id, user_id=user_id)
        self.session.add(link)
        await self.session.flush()
        return link

    async def remove_user_link(self, tenant_id: UUID, user_id: UUID) -> None:
        stmt = select(TenantUser).where(
            TenantUser.tenant_id == tenant_id,
            TenantUser.user_id == user_id,
        )
        result = await self.session.execute(stmt)
        link = result.scalar_one_or_none()
        if link:
            await self.session.delete(link)
            await self.session.flush()

    async def get_by_code(self, code: str) -> Optional[Tenant]:
        stmt = select(Tenant).where(Tenant.code == code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, tenant_id: UUID) -> Optional[Tenant]:
        stmt = select(Tenant).where(Tenant.tenant_id == tenant_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_users(self, tenant_id: UUID) -> Optional[Tenant]:
        stmt = (
            select(Tenant)
            .where(Tenant.tenant_id == tenant_id)
            .options(selectinload(Tenant.users).selectinload(TenantUser.user))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_first_by_user(self, user_id: UUID) -> Optional[Tenant]:
        stmt = (
            select(Tenant)
            .join(TenantUser, TenantUser.tenant_id == Tenant.tenant_id)
            .where(TenantUser.user_id == user_id)
            .order_by(Tenant.created_at)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def is_user_bound(self, tenant_id: UUID, user_id: UUID) -> bool:
        stmt = select(TenantUser).where(
            TenantUser.tenant_id == tenant_id,
            TenantUser.user_id == user_id,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def list_with_users(self) -> List[Tenant]:
        stmt = select(Tenant).options(selectinload(Tenant.users).selectinload(TenantUser.user))
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all())

    async def update_expires_at(self, tenant: Tenant, expires_at: datetime | None) -> Tenant:
        tenant.expires_at = expires_at
        await self.session.flush()
        return tenant
