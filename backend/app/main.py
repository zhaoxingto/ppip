from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.db import AsyncSessionLocal, engine
from app.utils.bootstrap import ensure_super_admin


def create_application() -> FastAPI:
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with AsyncSessionLocal() as session:
            await ensure_super_admin(session)
            await session.commit()
        yield
        await engine.dispose()

    application = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
    allow_origins = settings.cors_allow_origins or ["*"]
    application.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_application()


@app.get("/", summary="根路径")
async def root() -> dict[str, str]:
    """提供默认欢迎信息。"""
    return {"message": "Welcome to the SaaS Inventory API"}
