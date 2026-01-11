from datetime import datetime, timezone

import pytest

from app.core.db import AsyncSessionLocal
from app.utils.bootstrap import ensure_super_admin


@pytest.mark.asyncio
async def test_company_account_logs(client):
    async with AsyncSessionLocal() as session:
        await ensure_super_admin(session)
        await session.commit()

    register_payload = {
        "register_type": "company",
        "username": "OwnerLogs",
        "password": "StrongPass123",
        "phone": "13800000000",
        "email": "owner.logs@example.com",
        "company_name": "Logistics",
    }
    resp = await client.post("/api/v1/auth/register", json=register_payload)
    assert resp.status_code == 201

    login_payload = {
        "login_type": "username",
        "identifier": "OwnerLogs",
        "password": "StrongPass123",
    }
    resp = await client.post("/api/v1/auth/login", json=login_payload)
    assert resp.status_code == 200
    tokens = resp.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    create_payload = {
        "username": "workerlogs",
        "email": "worker.logs@example.com",
        "phone": "13911112222",
        "password": "WorkerPass1",
    }
    resp = await client.post("/api/v1/users/me/accounts", json=create_payload, headers=headers)
    assert resp.status_code == 201
    sub_account_id = resp.json()["user_id"]

    resp = await client.delete(f"/api/v1/users/me/accounts/{sub_account_id}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/users/me/logs", headers=headers)
    assert resp.status_code == 200
    logs = resp.json()
    actions = [log["action"] for log in logs]
    assert "sub_account_created" in actions
    assert "sub_account_deleted" in actions



