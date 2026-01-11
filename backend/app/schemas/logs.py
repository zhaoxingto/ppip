from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AuditLogResponse(BaseModel):
    id: int
    occurred_at: datetime
    actor_id: Optional[str] = None
    actor_name: Optional[str] = None
    action: str = Field(..., description="操作类型")
    detail: dict = Field(default_factory=dict, description="附加信息")
