from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class SubAccountCreate(BaseModel):
    username: str = Field(..., max_length=128, description="子账号用户名")
    email: EmailStr = Field(..., description="子账号邮箱")
    phone: str | None = Field(None, max_length=32, description="联系电话，可选")
    password: str = Field(..., min_length=8, description="初始密码，至少 8 位")


class SubAccountResponse(BaseModel):
    user_id: str
    email: EmailStr
    username: str
    phone: str | None
    role: str
    created_at: datetime
