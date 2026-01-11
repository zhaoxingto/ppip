from fastapi import APIRouter

from app.api.v1.auth import router as auth_router

router = APIRouter()
router.include_router(auth_router)


@router.get("/health", summary="健康检查")
async def health_check() -> dict[str, str]:
    """返回服务的运行状态，供探活和监控使用。"""
    return {"status": "ok"}


@router.get("/info", summary="应用信息")
async def app_info() -> dict[str, str]:
    """返回应用名称与调试状态。"""
    from app.core.config import get_settings

    settings = get_settings()
    return {"app_name": settings.app_name, "debug": str(settings.debug).lower()}
