from uuid import uuid4

import pytest


async def _register_and_login(client):
    unique = uuid4().hex[:8]
    phone_suffix = str(uuid4().int % 10**8).zfill(8)
    register_payload = {
        "register_type": "company",
        "username": f"order_owner_{unique}",
        "password": "StrongPass123",
        "phone": f"139{phone_suffix}",
        "email": f"order-owner-{unique}@example.com",
        "company_name": f"Order Co {unique}",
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


async def _create_customer(client, headers):
    payload = {
        "name": "Order Customer",
        "code": f"CUS-{uuid4().hex[:6]}",
        "contact_name": "Eva",
        "contact_phone": "13800000000",
    }
    resp = await client.post("/api/v1/settings/customers", json=payload, headers=headers)
    assert resp.status_code == 201
    return resp.json()


@pytest.mark.asyncio
async def test_order_crud_flow(client):
    headers = await _register_and_login(client)
    customer = await _create_customer(client, headers)

    order_payload = {
        "customer_id": customer["customer_id"],
        "payment_method": "wechat",
        "order_status": "pending",
        "paid_amount": 100,
        "items": [
            {
                "product_id": "SKU-001",
                "product_name": "Blue Shirt",
                "color": "Blue",
                "size": "L",
                "quantity": 1,
                "price": 199.99,
                "note": "First line item",
                "custom_field1": "Custom A",
                "custom_field2": "Custom B",
                "custom_field3": "Custom C",
            },
            {
                "product_id": "SKU-002",
                "product_name": "Gray Pants",
                "color": "Gray",
                "size": "32",
                "quantity": 2,
                "price": 299.50,
            },
        ],
    }
    resp = await client.post("/api/v1/orders", json=order_payload, headers=headers)
    assert resp.status_code == 201
    order = resp.json()
    assert order["payment_status"] == "unpaid"
    assert order["order_number"].startswith("SO")
    assert len(order["items"]) == 2
    assert order["total_amount"] == pytest.approx(199.99 + 299.50 * 2)
    assert order["paid_amount"] == 100

    resp = await client.get("/api/v1/orders", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    resp = await client.get(f"/api/v1/orders/{order['order_id']}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["order_id"] == order["order_id"]

    update_payload = {
        "payment_status": "paid",
        "paid_amount": 1000,
        "order_status": "fulfilled",
        "note": "Delivered to customer",
        "items": [
            {
                "product_id": "SKU-003",
                "product_name": "Gift Box",
                "color": "Red",
                "size": "One Size",
                "quantity": 3,
                "price": 49.90,
                "custom_field1": "Gift",
            }
        ],
    }
    resp = await client.put(f"/api/v1/orders/{order['order_id']}", json=update_payload, headers=headers)
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["payment_status"] == "paid"
    assert updated["order_status"] == "fulfilled"
    assert len(updated["items"]) == 1

    resp = await client.delete(f"/api/v1/orders/{order['order_id']}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get("/api/v1/orders", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []
