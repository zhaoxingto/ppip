from uuid import uuid4

import pytest


async def _register_and_login(client):
    unique = uuid4().hex[:8]
    phone_suffix = str(uuid4().int % 10**8).zfill(8)
    register_payload = {
        "register_type": "company",
        "username": f"settings_owner_{unique}",
        "password": "StrongPass123",
        "phone": f"138{phone_suffix}",
        "email": f"settings-owner-{unique}@example.com",
        "company_name": f"Settings Co {unique}",
    }
    resp = await client.post("/api/v1/auth/register", json=register_payload)
    assert resp.status_code == 201

    login_payload = {
        "login_type": "username",
        "identifier": register_payload["username"],
        "password": register_payload["password"],
    }
    resp = await client.post("/api/v1/auth/login", json=login_payload)
    assert resp.status_code == 200
    tokens = resp.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.mark.asyncio
async def test_basic_settings_supplier_crud(client):
    headers = await _register_and_login(client)

    supplier_payload = {
        "name": "Demo Supplier",
        "code": "SUP001",
        "contact_name": "Alice",
        "contact_phone": "13900000000",
        "email": "supplier@example.com",
    }
    resp = await client.post("/api/v1/settings/suppliers", json=supplier_payload, headers=headers)
    assert resp.status_code == 201
    supplier = resp.json()

    resp = await client.get("/api/v1/settings/suppliers", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    update_payload = {
        "name": "Demo Supplier Updated",
        "code": "SUP001",
        "contact_name": "Alice",
        "contact_phone": "13900000000",
        "email": "supplier@example.com",
        "address": "Shanghai Pudong",
        "note": "Preferred vendor",
    }
    resp = await client.put(
        f"/api/v1/settings/suppliers/{supplier['supplier_id']}",
        json=update_payload,
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Demo Supplier Updated"

    resp = await client.delete(f"/api/v1/settings/suppliers/{supplier['supplier_id']}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/settings/suppliers", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_basic_settings_customer_crud(client):
    headers = await _register_and_login(client)

    customer_payload = {
        "name": "Demo Customer",
        "code": "CUS001",
        "contact_name": "Bob",
        "contact_phone": "13700000000",
        "email": "customer@example.com",
    }
    resp = await client.post("/api/v1/settings/customers", json=customer_payload, headers=headers)
    assert resp.status_code == 201
    customer = resp.json()

    resp = await client.get("/api/v1/settings/customers", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    update_payload = {
        "name": "Demo Customer Updated",
        "code": "CUS002",
        "contact_name": "Bob",
        "contact_phone": "13700000000",
        "email": "customer@example.com",
        "address": "Beijing Road",
        "note": "VIP",
    }
    resp = await client.put(
        f"/api/v1/settings/customers/{customer['customer_id']}",
        json=update_payload,
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["code"] == "CUS002"

    resp = await client.delete(f"/api/v1/settings/customers/{customer['customer_id']}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/settings/customers", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_basic_settings_product_crud(client):
    headers = await _register_and_login(client)

    product_payload = {
        "name": "Deluxe Door",
        "size": "900x2100",
        "spec": "Solid Wood",
        "color": "Walnut",
        "cover_board": "Oak Cover",
        "trim": "Classic Trim",
        "lock_hole": "Standard",
        "status": "ACTIVE",
        "price": 1888.88,
        "quantity": 10,
    }
    resp = await client.post("/api/v1/settings/finished-products", json=product_payload, headers=headers)
    assert resp.status_code == 201
    product = resp.json()
    assert product["name"] == "Deluxe Door"

    resp = await client.get("/api/v1/settings/finished-products", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    update_payload = {
        "name": "Deluxe Door",
        "size": "950x2150",
        "spec": "Solid Wood",
        "color": "Walnut",
        "cover_board": "Oak Cover",
        "trim": "Modern Trim",
        "lock_hole": "Smart Lock",
        "status": "INACTIVE",
        "price": 1988.00,
        "quantity": 8,
    }
    resp = await client.put(
        f"/api/v1/settings/finished-products/{product['product_id']}",
        json=update_payload,
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "INACTIVE"

    resp = await client.delete(f"/api/v1/settings/finished-products/{product['product_id']}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/settings/finished-products", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_basic_settings_measure_unit_crud(client):
    headers = await _register_and_login(client)

    unit_payload = {
        "name": "Box",
        "symbol": "BX",
        "description": "Carton box",
    }
    resp = await client.post("/api/v1/settings/units", json=unit_payload, headers=headers)
    assert resp.status_code == 201
    unit = resp.json()

    resp = await client.get("/api/v1/settings/units", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    update_payload = {
        "name": "Large Box",
        "symbol": "LBX",
        "description": "Large carton box",
    }
    resp = await client.put(
        f"/api/v1/settings/units/{unit['unit_id']}",
        json=update_payload,
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["symbol"] == "LBX"

    resp = await client.delete(f"/api/v1/settings/units/{unit['unit_id']}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/settings/units", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_basic_settings_warehouse_crud(client):
    headers = await _register_and_login(client)

    warehouse_payload = {
        "name": "Main Warehouse",
        "code": "WH001",
        "manager": "Carol",
        "phone": "13600000000",
    }
    resp = await client.post("/api/v1/settings/warehouses", json=warehouse_payload, headers=headers)
    assert resp.status_code == 201
    warehouse = resp.json()

    resp = await client.get("/api/v1/settings/warehouses", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    update_payload = {
        "name": "Secondary Warehouse",
        "code": "WH002",
        "manager": "Carol",
        "phone": "13600000000",
        "address": "Logistics Park",
        "note": "24/7 access",
    }
    resp = await client.put(
        f"/api/v1/settings/warehouses/{warehouse['warehouse_id']}",
        json=update_payload,
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["code"] == "WH002"

    resp = await client.delete(f"/api/v1/settings/warehouses/{warehouse['warehouse_id']}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/settings/warehouses", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_basic_settings_finance_account_crud(client):
    headers = await _register_and_login(client)

    account_payload = {
        "name": "Main Account",
        "code": "AC001",
        "bank_name": "Bank of Tests",
        "account_number": "6222000000000000",
    }
    resp = await client.post("/api/v1/settings/accounts", json=account_payload, headers=headers)
    assert resp.status_code == 201
    account = resp.json()

    resp = await client.get("/api/v1/settings/accounts", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    update_payload = {
        "name": "Secondary Account",
        "code": "AC002",
        "bank_name": "Bank of Tests",
        "account_number": "6222000000000000",
        "note": "For overseas payments",
    }
    resp = await client.put(
        f"/api/v1/settings/accounts/{account['account_id']}",
        json=update_payload,
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Secondary Account"

    resp = await client.delete(f"/api/v1/settings/accounts/{account['account_id']}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/settings/accounts", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []
