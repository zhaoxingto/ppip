from __future__ import annotations

import random

from typing import Protocol


class TenantCodeLookup(Protocol):
    async def get_by_code(self, code: str): ...  # pragma: no cover


async def generate_company_code(
    repo: TenantCodeLookup,
    *,
    length: int = 5,
    max_attempts: int = 50,
) -> str:
    """生成唯一的公司编码。

    - length: 编码长度，默认 5 位数字。
    - max_attempts: 最大尝试次数，超过则视为冲突过多。
    """
    for _ in range(max_attempts):
        code = f"{random.randrange(10 ** (length - 1), 10 ** length):0{length}d}"
        exists = await repo.get_by_code(code)
        if not exists:
            return code
    raise RuntimeError("无法生成唯一的公司编码，请稍后再试")
