from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class AdminTenantUser(BaseModel):
    user_id: str
    email: EmailStr
    username: str
    role: str
    phone: str | None
    created_at: datetime
    last_login_at: datetime | None


class AdminTenantDetail(BaseModel):
    tenant_id: str
    name: str
    code: str
    status: str
    created_at: datetime
    updated_at: datetime
    expires_at: datetime | None
    users: list[AdminTenantUser]


class AdminTenantCreate(BaseModel):
    name: str = Field(..., max_length=128, description="公司名称")
    code: str | None = Field(None, max_length=64, description="公司编码，可为空自动生成")
    expires_at: datetime | None = Field(None, description="使用截止时间，可为空表示不限期")
    admin_email: EmailStr = Field(..., description="管理员邮箱")
    admin_username: str = Field(..., max_length=128, description="管理员登录名")
    admin_phone: str | None = Field(None, max_length=32, description="管理员联系电话")
    admin_password: str = Field(..., min_length=8, description="管理员初始密码")


class AdminTenantUpdate(BaseModel):
    expires_at: datetime | None = Field(None, description="新的截止时间，空表示不限期")
    status: str | None = Field(None, description="公司状态，可选值例如 ACTIVE/INACTIVE")


class AdminTenantUpdateResponse(BaseModel):
    tenant_id: str
    expires_at: datetime | None
    status: str


class AdminUserDetail(BaseModel):
    user_id: str
    email: EmailStr
    username: str
    phone: str | None
    role: str
    tenant_id: str | None
    tenant_name: str | None
    tenant_code: str | None
    last_login_at: datetime | None
    created_at: datetime


class AdminPasswordUpdate(BaseModel):
    new_password: str = Field(..., min_length=8, description="新密码，至少 8 位")


class ImpersonationTokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None
    tenant_id: str
    user_id: str
