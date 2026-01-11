from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from uuid import uuid4

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
settings = get_settings()


def hash_password(password: str) -> str:
    """生成密码哈希，使用 bcrypt。"""
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """校验原始密码与哈希是否匹配。"""
    return pwd_context.verify(password, hashed_password)


def _build_token(data: Dict[str, Any], expires_delta: timedelta, token_type: str) -> str:
    """内部工具：创建带过期时间的 JWT。"""
    payload = data.copy()
    expire = datetime.now(tz=timezone.utc) + expires_delta
    payload.update({"exp": expire, "jti": uuid4().hex, "token_type": token_type})
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(subject: str, tenant_id: str, expires_minutes: int | None = None) -> str:
    """生成访问令牌，默认使用配置的过期时间。"""
    minutes = expires_minutes or settings.access_token_expire_minutes
    return _build_token(
        {"sub": subject, "tenant_id": tenant_id},
        timedelta(minutes=minutes),
        token_type="access",
    )


def create_refresh_token(subject: str, tenant_id: str, expires_minutes: int | None = None) -> str:
    """生成刷新令牌，有更长的有效期。"""
    minutes = expires_minutes or settings.refresh_token_expire_minutes
    return _build_token(
        {"sub": subject, "tenant_id": tenant_id},
        timedelta(minutes=minutes),
        token_type="refresh",
    )

def decode_token(token: str) -> Optional[dict[str, Any]]:
    """解码 JWT，失败时返回 None。"""
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
    except JWTError:
        return None


