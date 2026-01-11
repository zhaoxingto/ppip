import pytest


@pytest.mark.asyncio
async def test_company_admin_manage_sub_accounts(client):
    register_payload = {
        "register_type": "company",
        "username": "Owner",
        "password": "StrongPass123",
        "phone": "13800000000",
        "email": "owner@example.com",
        "company_name": "Acme Ltd",
    }
    resp = await client.post("/api/v1/auth/register", json=register_payload)
    assert resp.status_code == 201

    login_payload = {
        "login_type": "username",
        "identifier": "Owner",
        "password": "StrongPass123",
    }
    resp = await client.post("/api/v1/auth/login", json=login_payload)
    assert resp.status_code == 200
    tokens = resp.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    # initially only company admin itself
    resp = await client.get("/api/v1/users/me/accounts", headers=headers)
    assert resp.status_code == 200
    accounts = resp.json()
    assert len(accounts) == 1
    assert accounts[0]["username"] == "Owner"
    owner_id = accounts[0]["user_id"]

    # create a sub account
    create_payload = {
        "username": "worker1",
        "email": "worker1@example.com",
        "phone": "13900000000",
        "password": "WorkerPass1",
    }
    resp = await client.post("/api/v1/users/me/accounts", json=create_payload, headers=headers)
    assert resp.status_code == 201
    sub_account = resp.json()
    assert sub_account["username"] == "worker1"
    assert sub_account["role"] == "user"

    # list again should include new account
    resp = await client.get("/api/v1/users/me/accounts", headers=headers)
    assert resp.status_code == 200
    accounts = resp.json()
    assert any(acc["username"] == "worker1" for acc in accounts)

    # delete sub account
    resp = await client.delete(f"/api/v1/users/me/accounts/{sub_account['user_id']}", headers=headers)
    assert resp.status_code == 204

    # verify removal
    resp = await client.get("/api/v1/users/me/accounts", headers=headers)
    assert resp.status_code == 200
    accounts = resp.json()
    assert all(acc["username"] != "worker1" for acc in accounts)

    # attempt to delete self should fail
    resp = await client.delete(f"/api/v1/users/me/accounts/{owner_id}", headers=headers)
    assert resp.status_code == 400
