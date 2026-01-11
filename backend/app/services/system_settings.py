from __future__ import annotations

from dataclasses import dataclass

from app.core.config import get_settings
from app.repositories.system_settings import SystemSettingsRepository
from app.schemas.system_settings import TokenConfigResponse, TokenConfigUpdate
from app.utils import errors


settings = get_settings()


@dataclass
class TokenTTL:
    access_minutes: int
    refresh_minutes: int


class SystemSettingsService:
    """Manage mutable system-level settings stored in the database."""

    MIN_ACCESS_MINUTES = 5
    MAX_ACCESS_MINUTES = 24 * 60
    MIN_REFRESH_MINUTES = 60
    MAX_REFRESH_MINUTES = 60 * 24 * 60  # up to ~60 days

    def __init__(self, repo: SystemSettingsRepository) -> None:
        self.repo = repo

    async def get_token_config(self) -> TokenConfigResponse:
        config = await self.repo.get_token_config()
        return TokenConfigResponse(
            access_token_expire_minutes=int(
                config.get("access_token_expire_minutes", settings.access_token_expire_minutes)
            ),
            refresh_token_expire_minutes=int(
                config.get("refresh_token_expire_minutes", settings.refresh_token_expire_minutes)
            ),
        )

    async def update_token_config(self, payload: TokenConfigUpdate) -> TokenConfigResponse:
        access = payload.access_token_expire_minutes
        refresh = payload.refresh_token_expire_minutes

        if access < self.MIN_ACCESS_MINUTES or access > self.MAX_ACCESS_MINUTES:
            errors.bad_request(
                f"访问令牌时长需在 {self.MIN_ACCESS_MINUTES}~{self.MAX_ACCESS_MINUTES} 分钟之间",
                "Access token TTL out of range",
            )
        if refresh < self.MIN_REFRESH_MINUTES or refresh > self.MAX_REFRESH_MINUTES:
            errors.bad_request(
                f"刷新令牌时长需在 {self.MIN_REFRESH_MINUTES}~{self.MAX_REFRESH_MINUTES} 分钟之间",
                "Refresh token TTL out of range",
            )

        if refresh <= access:
            errors.bad_request("刷新令牌有效期需大于访问令牌", "Refresh TTL must be larger than access TTL")

        await self.repo.set_token_config(access, refresh)
        return TokenConfigResponse(
            access_token_expire_minutes=access,
            refresh_token_expire_minutes=refresh,
        )

    async def load_token_ttl(self) -> TokenTTL:
        config = await self.get_token_config()
        return TokenTTL(
            access_minutes=config.access_token_expire_minutes,
            refresh_minutes=config.refresh_token_expire_minutes,
        )
