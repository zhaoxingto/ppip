from datetime import datetime, timedelta, timezone
from uuid import UUID

import pytest

from app.core.config import get_settings
from app.core.db import AsyncSessionLocal
from app.models import Tenant
from app.utils.bootstrap import ensure_super_admin


@pytest.mark.asyncio
async def test_tenant_expiration_blocks_login(client):
    async with AsyncSessionLocal() as session:
        await ensure_super_admin(session)
        await session.commit()

    register_payload = {
        "register_type": "company",
        "username": "CompanyAdmin",
        "password": "StrongPass123",
        "phone": "13800000000",
        "email": "company@example.com",
        "company_name": "Test Corp",
    }
    resp = await client.post("/api/v1/auth/register", json=register_payload)
    assert resp.status_code == 201
    tenant_id = UUID(resp.json()["tenant"]["tenant_id"])

    async with AsyncSessionLocal() as session:
        tenant = await session.get(Tenant, tenant_id)
        tenant.expires_at = datetime.now(timezone.utc) - timedelta(days=1)
        await session.commit()

    login_payload = {
        "login_type": "username",
        "identifier": "CompanyAdmin",
        "password": "StrongPass123",
    }
    resp = await client.post("/api/v1/auth/login", json=login_payload)
    assert resp.status_code == 403
    data = resp.json()
    assert data["detail"]["code"] == "TENANT_EXPIRED"
    assert data["detail"]["meta"]["tenant_name"] == "Test Corp"


@pytest.mark.asyncio
async def test_super_admin_account_management(client):
    async with AsyncSessionLocal() as session:
        await ensure_super_admin(session)
        await session.commit()

    settings = get_settings()

    login_payload = {
        "login_type": "username",
        "identifier": settings.super_admin_username,
        "password": settings.super_admin_password,
    }
    resp = await client.post("/api/v1/auth/login", json=login_payload)
    assert resp.status_code == 200
    tokens = resp.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    create_payload = {
        "name": "Premium Corp",
        "code": "PREM01",
        "expires_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "admin_email": "premium-admin@example.com",
        "admin_username": "PremiumAdmin",
        "admin_phone": "13900000000",
        "admin_password": "Premium123",
    }
    resp = await client.post("/api/v1/admin/tenants", json=create_payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Premium Corp"
    assert any(user["role"] == "company_admin" for user in data["users"])

    # super admin should see last login times
    resp = await client.get("/api/v1/admin/users", headers=headers)
    assert resp.status_code == 200
    users = resp.json()
    super_admin_entry = next(u for u in users if u["username"] == settings.super_admin_username)
    assert super_admin_entry["last_login_at"] is not None

    premium_entry = next(u for u in users if u["username"] == "PremiumAdmin")
    premium_user_id = premium_entry["user_id"]

    # update password for PremiumAdmin
    resp = await client.patch(
        f"/api/v1/admin/users/{premium_user_id}/password",
        json={"new_password": "Premium456"},
        headers=headers,
    )
    assert resp.status_code == 204

    # login with new password should succeed and update last_login_at on subsequent fetch
    resp = await client.post(
        "/api/v1/auth/login",
        json={"login_type": "username", "identifier": "PremiumAdmin", "password": "Premium456"},
    )
    assert resp.status_code == 200

    resp = await client.get("/api/v1/admin/users", headers=headers)
    assert resp.status_code == 200
    users = resp.json()
    premium_entry = next(u for u in users if u["username"] == "PremiumAdmin")
    assert premium_entry["last_login_at"] is not None

    resp = await client.get("/api/v1/admin/tenants", headers=headers)
    assert resp.status_code == 200
    tenants = resp.json()
    assert any(t["code"] == "PREM01" for t in tenants)
