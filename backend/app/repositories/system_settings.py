from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import SystemSetting


class SystemSettingsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_keys(self, keys: list[str]) -> dict[str, str]:
        if not keys:
            return {}
        result = await self.session.execute(select(SystemSetting).where(SystemSetting.key.in_(keys)))
        records = result.scalars().all()
        return {setting.key: setting.value for setting in records}

    async def upsert(self, key: str, value: str, description: str | None = None) -> None:
        entity = await self.session.get(SystemSetting, key)
        if entity is None:
            entity = SystemSetting(key=key, value=value, description=description)
            self.session.add(entity)
        else:
            entity.value = value
            if description is not None:
                entity.description = description

    async def get_token_config(self) -> dict[str, str]:
        keys = ["access_token_expire_minutes", "refresh_token_expire_minutes"]
        return await self.get_by_keys(keys)

    async def set_token_config(self, access_minutes: int, refresh_minutes: int) -> None:
        await self.upsert("access_token_expire_minutes", str(access_minutes), "Access token TTL (minutes)")
        await self.upsert("refresh_token_expire_minutes", str(refresh_minutes), "Refresh token TTL (minutes)")
