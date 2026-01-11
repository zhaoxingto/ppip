import pytest


@pytest.mark.asyncio
async def test_register_login_refresh_logout_flow(client):
    register_company_payload = {
        "register_type": "company",
        "username": "Alice",
        "password": "strongpass123",
        "phone": "13800138000",
        "email": "alice@example.com",
        "company_name": "ACME",
    }
    resp = await client.post("/api/v1/auth/register", json=register_company_payload)
    assert resp.status_code == 201
    data = resp.json()
    company_code = data["tenant"]["code"]

    login_payload = {
        "login_type": "username",
        "identifier": "Alice",
        "password": "strongpass123",
    }
    resp = await client.post("/api/v1/auth/login", json=login_payload)
    assert resp.status_code == 200
    login_data = resp.json()
    access_token = login_data["access_token"]
    refresh_token = login_data["refresh_token"]

    headers = {"Authorization": f"Bearer {access_token}"}
    resp = await client.get("/api/v1/auth/me", headers=headers)
    assert resp.status_code == 200
    me_data = resp.json()
    assert me_data['email'] == 'alice@example.com'
    resp = await client.get("/api/v1/users/me/menus", headers=headers)
    assert resp.status_code == 200
    menus = resp.json()
    assert any(menu['name'] == 'dashboard' for menu in menus)

    # refresh token
    resp = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    refreshed = resp.json()
    new_access = refreshed["access_token"]
    new_refresh = refreshed["refresh_token"]

    headers_new = {"Authorization": f"Bearer {new_access}"}
    resp = await client.get("/api/v1/auth/me", headers=headers_new)
    assert resp.status_code == 200

    # logout using new tokens
    resp = await client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": new_refresh},
        headers=headers_new,
    )
    assert resp.status_code == 204

    # access token should now be revoked
    resp = await client.get("/api/v1/auth/me", headers=headers_new)
    assert resp.status_code == 401

    # refresh token should also be revoked
    resp = await client.post("/api/v1/auth/refresh", json={"refresh_token": new_refresh})
    assert resp.status_code == 401
