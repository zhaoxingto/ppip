from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class MenuItem(BaseModel):
    name: str = Field(..., description="路由名称")
    title: str = Field(..., description="菜单标题")
    path: str = Field(..., description="路由路径")
    icon: Optional[str] = Field(None, description="图标名称")
    children: List['MenuItem'] = Field(default_factory=list)


MenuItem.model_rebuild()
