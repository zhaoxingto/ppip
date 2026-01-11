from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from app.repositories.auth import TenantRepository, UserRepository
from app.repositories.token import TokenRepository
from app.schemas import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    RegisterType,
    TenantCreate,
    TenantResponse,
    TokenPair,
    TokenPayload,
    UserResponse,
)
from app.services.system_settings import SystemSettingsService
from app.utils import errors
from app.utils.code_generator import generate_company_code
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def _check_tenant_availability(tenant) -> None:
    if tenant.expires_at:
        tenant_expires_at = tenant.expires_at
        if tenant_expires_at.tzinfo is None or tenant_expires_at.tzinfo.utcoffset(tenant_expires_at) is None:
            tenant_expires_at = tenant_expires_at.replace(tzinfo=timezone.utc)
        if tenant_expires_at <= datetime.now(timezone.utc):
            errors.tenant_expired(tenant.name, tenant_expires_at.astimezone(timezone.utc).isoformat())


class AuthService:
    """Authentication and tenant related service layer."""

    def __init__(
        self,
        user_repo: UserRepository,
        tenant_repo: TenantRepository,
        token_repo: TokenRepository,
        system_settings_service: SystemSettingsService,
    ) -> None:
        self.user_repo = user_repo
        self.tenant_repo = tenant_repo
        self.token_repo = token_repo
        self.system_settings_service = system_settings_service

    async def register(self, payload: RegisterRequest) -> AuthResponse:
        """Register company or user according to request type."""
        existing_user = await self.user_repo.get_by_email(payload.email)
        if existing_user:
            errors.bad_request("邮箱已被使用", "Email already registered")

        if payload.register_type == RegisterType.COMPANY:
            company_code = await generate_company_code(self.tenant_repo)
            tenant_entity = await self.tenant_repo.create(name=payload.company_name or "", code=company_code)
            role = "company_admin"
        else:
            tenant_entity = await self.tenant_repo.get_by_code(payload.company_code or "")
            if not tenant_entity:
                errors.not_found("公司码不存在", "Company code not found")
            company_code = tenant_entity.code
            role = "user"

        user = await self.user_repo.create(
            email=payload.email,
            username=payload.username,
            phone=payload.phone,
            hashed_password=hash_password(payload.password),
            role=role,
        )
        user.last_login_at = datetime.now(timezone.utc)
        await self.tenant_repo.bind_user(tenant_entity.tenant_id, user.user_id)
        await self.user_repo.session.flush()

        ttl = await self.system_settings_service.load_token_ttl()
        tokens = TokenPair(
            access_token=create_access_token(
                str(user.user_id), str(tenant_entity.tenant_id), expires_minutes=ttl.access_minutes
            ),
            refresh_token=create_refresh_token(
                str(user.user_id), str(tenant_entity.tenant_id), expires_minutes=ttl.refresh_minutes
            ),
        )

        return AuthResponse(
            user=UserResponse(
                user_id=str(user.user_id),
                email=user.email,
                username=user.username,
                phone=user.phone,
                role=user.role,
            ),
            tenant=TenantResponse(
                tenant_id=str(tenant_entity.tenant_id),
                name=tenant_entity.name,
                code=company_code,
                expires_at=tenant_entity.expires_at,
            ),
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
        )

    async def login(self, payload: LoginRequest) -> AuthResponse:
        """Validate login and return tokens."""
        if payload.login_type == "username":
            user = await self.user_repo.get_by_username(payload.identifier)
        else:
            user = await self.user_repo.get_by_phone(payload.identifier)

        if not user or not verify_password(payload.password, user.hashed_password):
            errors.unauthorized("用户名或手机号或密码错误", "Invalid credentials")

        tenant = await self.tenant_repo.get_first_by_user(user.user_id)
        if not tenant:
            errors.forbidden("当前账号未绑定任何公司", "User not linked to any tenant")

        _check_tenant_availability(tenant)

        ttl = await self.system_settings_service.load_token_ttl()
        tokens = TokenPair(
            access_token=create_access_token(
                str(user.user_id), str(tenant.tenant_id), expires_minutes=ttl.access_minutes
            ),
            refresh_token=create_refresh_token(
                str(user.user_id), str(tenant.tenant_id), expires_minutes=ttl.refresh_minutes
            ),
        )
        user.last_login_at = datetime.now(timezone.utc)
        await self.user_repo.session.flush()
        return AuthResponse(
            user=UserResponse(
                user_id=str(user.user_id),
                email=user.email,
                username=user.username,
                phone=user.phone,
                role=user.role,
            ),
            tenant=TenantResponse(
                tenant_id=str(tenant.tenant_id),
                name=tenant.name,
                code=tenant.code,
                expires_at=tenant.expires_at,
            ),
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
        )

    async def refresh(self, refresh_token: str) -> AuthResponse:
        """Use refresh token to obtain a new token pair."""
        payload_data = decode_token(refresh_token)
        if not payload_data:
            errors.unauthorized("刷新令牌无效或已过期", "Refresh token invalid or expired")

        payload = TokenPayload(**payload_data)
        if payload.token_type != "refresh":
            errors.unauthorized("请使用刷新令牌", "Refresh token required")

        if await self.token_repo.is_revoked(payload.jti):
            errors.unauthorized("刷新令牌已失效，请重新登录", "Refresh token revoked")

        user, tenant = await self._ensure_membership(payload)
        _check_tenant_availability(tenant)

        await self.token_repo.revoke(
            payload.jti,
            payload.token_type,
            datetime.fromtimestamp(payload.exp, tz=timezone.utc),
        )

        ttl = await self.system_settings_service.load_token_ttl()
        access_token = create_access_token(
            str(user.user_id), str(tenant.tenant_id), expires_minutes=ttl.access_minutes
        )
        new_refresh_token = create_refresh_token(
            str(user.user_id), str(tenant.tenant_id), expires_minutes=ttl.refresh_minutes
        )

        return AuthResponse(
            user=UserResponse(
                user_id=str(user.user_id),
                email=user.email,
                username=user.username,
                phone=user.phone,
                role=user.role,
            ),
            tenant=TenantResponse(
                tenant_id=str(tenant.tenant_id),
                name=tenant.name,
                code=tenant.code,
                expires_at=tenant.expires_at,
            ),
            access_token=access_token,
            refresh_token=new_refresh_token,
        )

    async def logout(self, access_token: str, refresh_token: str | None) -> None:
        """Revoke current access and optional refresh token."""
        for token_value in filter(None, [access_token, refresh_token]):
            payload_data = decode_token(token_value)
            if not payload_data:
                errors.unauthorized("令牌无效或已过期", "Token invalid or expired")
            payload = TokenPayload(**payload_data)
            await self.token_repo.revoke(
                payload.jti,
                payload.token_type,
                datetime.fromtimestamp(payload.exp, tz=timezone.utc),
            )

    async def create_tenant_for_user(self, user_id: str, payload: TenantCreate) -> TenantResponse:
        """Allow existing user to create additional tenant."""
        code = payload.code
        if code:
            if await self.tenant_repo.get_by_code(code):
                errors.conflict("公司编码已存在", "Company code already exists")
        else:
            code = await generate_company_code(self.tenant_repo)

        tenant_entity = await self.tenant_repo.create(name=payload.name, code=code)
        await self.tenant_repo.bind_user(tenant_entity.tenant_id, UUID(user_id))
        return TenantResponse(
            tenant_id=str(tenant_entity.tenant_id),
            name=tenant_entity.name,
            code=tenant_entity.code,
            expires_at=tenant_entity.expires_at,
        )

    async def _ensure_membership(self, payload: TokenPayload):
        user = await self.user_repo.get_by_id(UUID(payload.sub))
        if not user:
            errors.unauthorized("用户不存在", "User not found")

        tenant = await self.tenant_repo.get_by_id(UUID(payload.tenant_id))
        if not tenant:
            errors.unauthorized("租户不存在", "Tenant not found")

        if not await self.tenant_repo.is_user_bound(tenant.tenant_id, user.user_id):
            errors.forbidden("用户未绑定该公司", "User not linked to tenant")

        _check_tenant_availability(tenant)
        return user, tenant
