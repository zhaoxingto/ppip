from functools import lru_cache
from typing import Optional

from pydantic import EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    app_name: str = "SaaS Inventory"
    api_v1_prefix: str = "/api/v1"
    debug: bool = True

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/saas_inventory"
    database_echo: bool = False

    secret_key: str = "CHANGE_ME"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7
    jwt_algorithm: str = "HS256"

    redis_url: Optional[str] = None
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    super_admin_email: EmailStr = "superadmin@example.com"
    super_admin_username: str = "superadmin"
    super_admin_phone: str = "00000000000"
    super_admin_password: str = "ChangeMe123!"
    super_admin_tenant_name: str = "Global Control Center"
    super_admin_tenant_code: str = "GLOBAL"
    cors_allow_origins: list[str] = ["http://127.0.0.1:5173", "http://localhost:5173"]
    @property
    def sync_database_url(self) -> str:
        """Provide sync URL for tooling (Alembic)."""
        if self.database_url.startswith("sqlite+aiosqlite"):
            return self.database_url.replace("sqlite+aiosqlite", "sqlite")
        if self.database_url.startswith("postgresql+asyncpg"):
            return self.database_url.replace("+asyncpg", "")
        return self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()

