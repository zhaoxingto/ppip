from __future__ import annotations

from pydantic import BaseModel, Field


class TokenConfigResponse(BaseModel):
    access_token_expire_minutes: int = Field(..., ge=5, le=1440, description="访问令牌有效期（分钟）")
    refresh_token_expire_minutes: int = Field(..., ge=60, le=86400, description="刷新令牌有效期（分钟）")


class TokenConfigUpdate(BaseModel):
    access_token_expire_minutes: int = Field(..., ge=5, le=1440, description="访问令牌有效期（分钟）")
    refresh_token_expire_minutes: int = Field(..., ge=60, le=86400, description="刷新令牌有效期（分钟）")
