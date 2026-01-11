from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RevokedToken


class TokenRepository:
    """存储和查询被吊销的令牌。"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def is_revoked(self, jti: str) -> bool:
        stmt = select(RevokedToken).where(RevokedToken.jti == jti)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def revoke(self, jti: str, token_type: str, expires_at: datetime) -> None:
        token = RevokedToken(jti=jti, token_type=token_type, expires_at=expires_at)
        self.session.add(token)
        await self.session.flush()

    async def purge_expired(self, now: datetime) -> int:
        stmt = select(RevokedToken).where(RevokedToken.expires_at < now)
        result = await self.session.execute(stmt)
        tokens = result.scalars().all()
        for token in tokens:
            await self.session.delete(token)
        await self.session.flush()
        return len(tokens)
