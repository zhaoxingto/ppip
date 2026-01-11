from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, model_validator


class RegisterType(str, Enum):
    COMPANY = "company"
    USER = "user"


class RegisterRequest(BaseModel):
    """注册请求，根据类型区分公司或个人用户。"""

    register_type: RegisterType = Field(..., description="注册类型：company 或 user")
    username: str = Field(..., max_length=128, description="用户名")
    password: str = Field(..., min_length=8, description="登录密码，至少 8 位")
    phone: str = Field(..., max_length=32, description="联系电话")
    email: EmailStr = Field(..., description="邮箱地址，需唯一")
    company_name: str | None = Field(None, max_length=128, description="公司名称，仅注册公司时必填")
    company_code: str | None = Field(None, max_length=64, description="公司编码，加入公司时填写")

    @model_validator(mode="after")
    def validate_company_fields(self) -> "RegisterRequest":
        if self.register_type == RegisterType.COMPANY:
            if not self.company_name:
                raise ValueError("注册公司必须填写公司名称")
        else:
            if not self.company_code:
                raise ValueError("加入公司必须填写公司编码")
        return self


class LoginRequest(BaseModel):
    """登录请求体。"""

    login_type: str = Field(..., pattern="^(username|phone)$", description="登录方式：username / phone")
    identifier: str = Field(..., description="用户名或手机号")
    password: str = Field(..., description="登录密码")


class TenantCreate(BaseModel):
    """创建租户（公司）通用请求体。"""

    name: str = Field(..., max_length=128, description="公司名称")
    code: str | None = Field(None, max_length=64, description="公司编码，可空则自动生成")


class TenantResponse(BaseModel):
    """公司信息响应结构。"""

    tenant_id: str
    name: str
    code: str
    expires_at: datetime | None = None


class UserResponse(BaseModel):
    """用户基础信息。"""

    user_id: str
    email: EmailStr
    username: str
    phone: str | None
    role: str


class AuthResponse(BaseModel):
    """登录/注册统一返回结构。"""

    user: UserResponse
    tenant: TenantResponse
    access_token: str
    refresh_token: str | None
    token_type: str = "bearer"


class TokenPair(BaseModel):
    """JWT 返回结构。"""

    access_token: str
    token_type: str = "bearer"
    refresh_token: str | None = None


class TokenPayload(BaseModel):
    """JWT 载荷，校验时使用。"""

    sub: str
    tenant_id: str
    exp: int
    jti: str
    token_type: str


class RefreshRequest(BaseModel):
    """刷新令牌请求体。"""

    refresh_token: str = Field(..., description="刷新令牌")


class LogoutRequest(BaseModel):
    """退出登录请求体。"""

    refresh_token: str | None = Field(None, description="刷新令牌，可选，若提供则一并注销")

