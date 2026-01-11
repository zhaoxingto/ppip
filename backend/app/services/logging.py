from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

LOG_SCHEMA_PREFIX = "log_"
AUDIT_TABLE_NAME = "audit_logs"


def _slugify(tenant_code: str) -> str:
    slug = re.sub(r"[^a-z0-9_]", "_", tenant_code.lower())
    slug = re.sub(r"_+", "_", slug).strip("_")
    if not slug:
        slug = "default"
    if not slug[0].isalpha():
        slug = f"a_{slug}"
    return slug


@dataclass(slots=True)
class LogRecord:
    action: str
    actor_id: Optional[str] = None
    actor_name: Optional[str] = None
    detail: Optional[dict[str, Any]] = None


class TenantLogManager:
    """Utility to record and query tenant scoped audit logs stored per tenant."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self._dialect: Optional[str] = None
        self._supports_schema: Optional[bool] = None
        self._prepared: set[str] = set()

    async def _init_backend(self) -> None:
        if self._dialect is None:
            conn = await self.session.connection()
            self._dialect = conn.engine.dialect.name
            self._supports_schema = self._dialect not in {"sqlite"}

    async def ensure_destination(self, tenant_code: str) -> tuple[Optional[str], str, bool]:
        await self._init_backend()
        assert self._supports_schema is not None
        slug = _slugify(tenant_code)
        if self._supports_schema:
            schema = f"{LOG_SCHEMA_PREFIX}{slug}"
            key = f"{schema}.{AUDIT_TABLE_NAME}"
            if key not in self._prepared:
                await self.session.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))
                await self.session.execute(
                    text(
                        f'''
                        CREATE TABLE IF NOT EXISTS "{schema}"."{AUDIT_TABLE_NAME}" (
                            id BIGSERIAL PRIMARY KEY,
                            occurred_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                            actor_id UUID,
                            actor_name TEXT,
                            action TEXT NOT NULL,
                            detail JSONB
                        )
                        '''
                    )
                )
                self._prepared.add(key)
            return schema, AUDIT_TABLE_NAME, True
        else:
            table = f"{LOG_SCHEMA_PREFIX}{slug}"
            if table not in self._prepared:
                await self.session.execute(
                    text(
                        f'''
                        CREATE TABLE IF NOT EXISTS "{table}" (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            occurred_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                            actor_id TEXT,
                            actor_name TEXT,
                            action TEXT NOT NULL,
                            detail TEXT
                        )
                        '''
                    )
                )
                self._prepared.add(table)
            return None, table, False

    async def log(self, tenant_code: str, record: LogRecord) -> None:
        schema, table, uses_schema = await self.ensure_destination(tenant_code)
        detail_json = json.dumps(record.detail or {})
        params = {
            "actor_id": record.actor_id,
            "actor_name": record.actor_name,
            "action": record.action,
            "detail": detail_json,
        }
        if uses_schema:
            await self.session.execute(
                text(
                    f'''
                    INSERT INTO "{schema}"."{table}" (actor_id, actor_name, action, detail)
                    VALUES (:actor_id, :actor_name, :action, CAST(:detail AS JSONB))
                    '''
                ),
                params,
            )
        else:
            await self.session.execute(
                text(
                    f'''
                    INSERT INTO "{table}" (actor_id, actor_name, action, detail)
                    VALUES (:actor_id, :actor_name, :action, :detail)
                    '''
                ),
                params,
            )

    async def fetch_logs(self, tenant_code: str, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        schema, table, uses_schema = await self.ensure_destination(tenant_code)
        query = (
            f'SELECT id, occurred_at, actor_id, actor_name, action, detail FROM "{schema}"."{table}" '
            'ORDER BY occurred_at DESC, id DESC LIMIT :limit OFFSET :offset'
            if uses_schema
            else f'SELECT id, occurred_at, actor_id, actor_name, action, detail FROM "{table}" '
            'ORDER BY occurred_at DESC, id DESC LIMIT :limit OFFSET :offset'
        )
        result = await self.session.execute(text(query), {"limit": limit, "offset": offset})
        rows = result.mappings().all()
        return [
            {
                "id": row["id"],
                "occurred_at": row["occurred_at"],
                "actor_id": row["actor_id"],
                "actor_name": row["actor_name"],
                "action": row["action"],
                "detail": self._parse_detail(row["detail"], uses_schema),
            }
            for row in rows
        ]

    @staticmethod
    def _parse_detail(value: Any, uses_schema: bool) -> dict[str, Any]:
        if value is None:
            return {}
        if uses_schema:
            return value or {}
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return {"raw": value}
        return value if isinstance(value, dict) else {"raw": value}

