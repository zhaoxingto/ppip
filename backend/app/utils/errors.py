from __future__ import annotations

from fastapi import HTTPException, status


def raise_business_error(code: str, zh: str, en: str, http_status: int, meta: dict | None = None) -> HTTPException:
    """统一的业务异常结构，包含中英文提示与可选元数据。"""
    detail: dict = {"code": code, "message": {"zh": zh, "en": en}}
    if meta:
        detail["meta"] = meta
    raise HTTPException(status_code=http_status, detail=detail)


def unauthorized(
    message_zh: str,
    message_en: str = "Unauthorized",
    code: str = "UNAUTHORIZED",
    meta: dict | None = None,
) -> HTTPException:
    raise_business_error(code, message_zh, message_en, status.HTTP_401_UNAUTHORIZED, meta=meta)


def forbidden(
    message_zh: str,
    message_en: str = "Forbidden",
    code: str = "FORBIDDEN",
    meta: dict | None = None,
) -> HTTPException:
    raise_business_error(code, message_zh, message_en, status.HTTP_403_FORBIDDEN, meta=meta)


def conflict(
    message_zh: str,
    message_en: str = "Conflict",
    code: str = "CONFLICT",
    meta: dict | None = None,
) -> HTTPException:
    raise_business_error(code, message_zh, message_en, status.HTTP_409_CONFLICT, meta=meta)


def not_found(
    message_zh: str,
    message_en: str = "Not Found",
    code: str = "NOT_FOUND",
    meta: dict | None = None,
) -> HTTPException:
    raise_business_error(code, message_zh, message_en, status.HTTP_404_NOT_FOUND, meta=meta)


def bad_request(
    message_zh: str,
    message_en: str = "Bad Request",
    code: str = "BAD_REQUEST",
    meta: dict | None = None,
) -> HTTPException:
    raise_business_error(code, message_zh, message_en, status.HTTP_400_BAD_REQUEST, meta=meta)


def server_error(
    message_zh: str,
    message_en: str = "Server Error",
    code: str = "SERVER_ERROR",
    meta: dict | None = None,
) -> HTTPException:
    raise_business_error(code, message_zh, message_en, status.HTTP_500_INTERNAL_SERVER_ERROR, meta=meta)


def tenant_expired(tenant_name: str, expires_at: str | None) -> HTTPException:
    meta = {"tenant_name": tenant_name, "expires_at": expires_at}
    raise_business_error(
        "TENANT_EXPIRED",
        "公司无法登录，已经超时，请续费",
        "Tenant subscription expired",
        status.HTTP_403_FORBIDDEN,
        meta=meta,
    )
