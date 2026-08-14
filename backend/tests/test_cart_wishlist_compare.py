import pytest
from fastapi.testclient import TestClient

def test_cart_endpoints(client: TestClient):
    user_id = "test_user_cart_123"
    
    # Get empty cart
    resp = client.get(f"/api/v1/cart/{user_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["userId"] == user_id
    assert data["items"] == []

    # Sync cart items
    items = [
        {"productId": "prod_1", "size": "M", "quantity": 2},
        {"productId": "prod_2", "size": "L", "quantity": 1}
    ]
    resp = client.post(f"/api/v1/cart/{user_id}", json={"items": items})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 2
    assert data["items"][0]["productId"] == "prod_1"
    assert data["items"][0]["quantity"] == 2

    # Add item or increment
    new_item = {"productId": "prod_1", "size": "M", "quantity": 1}
    resp = client.post(f"/api/v1/cart/{user_id}/item", json=new_item)
    assert resp.status_code == 200
    data = resp.json()
    # Quantity of prod_1 size M should be 3
    updated_item = next(i for i in data["items"] if i["productId"] == "prod_1" and i["size"] == "M")
    assert updated_item["quantity"] == 3

    # Clear cart
    resp = client.delete(f"/api/v1/cart/{user_id}")
    assert resp.status_code == 200

    resp = client.get(f"/api/v1/cart/{user_id}")
    assert resp.status_code == 200
    assert resp.json()["items"] == []

def test_wishlist_endpoints(client: TestClient):
    user_id = "test_user_wishlist_456"

    # Get empty wishlist
    resp = client.get(f"/api/v1/wishlist/{user_id}")
    assert resp.status_code == 200
    assert resp.json()["productIds"] == []

    # Toggle item (add)
    resp = client.post(f"/api/v1/wishlist/{user_id}/toggle", json={"productId": "p101"})
    assert resp.status_code == 200
    assert "p101" in resp.json()["productIds"]

    # Toggle item (remove)
    resp = client.post(f"/api/v1/wishlist/{user_id}/toggle", json={"productId": "p101"})
    assert resp.status_code == 200
    assert "p101" not in resp.json()["productIds"]

    # Sync full wishlist
    resp = client.put(f"/api/v1/wishlist/{user_id}", json={"productIds": ["p101", "p102", "p103"]})
    assert resp.status_code == 200
    assert len(resp.json()["productIds"]) == 3

    # Clear wishlist
    resp = client.delete(f"/api/v1/wishlist/{user_id}")
    assert resp.status_code == 200
    
    resp = client.get(f"/api/v1/wishlist/{user_id}")
    assert resp.json()["productIds"] == []

def test_compare_endpoints(client: TestClient):
    user_id = "test_user_compare_789"

    # Get empty compare list
    resp = client.get(f"/api/v1/compare/{user_id}")
    assert resp.status_code == 200
    assert resp.json()["productIds"] == []

    # Sync compare list
    resp = client.post(f"/api/v1/compare/{user_id}", json={"productIds": ["prod_a", "prod_b"]})
    assert resp.status_code == 200
    assert resp.json()["productIds"] == ["prod_a", "prod_b"]

    # Clear compare list
    resp = client.delete(f"/api/v1/compare/{user_id}")
    assert resp.status_code == 200

    resp = client.get(f"/api/v1/compare/{user_id}")
    assert resp.json()["productIds"] == []

def test_user_profile_and_addresses(client: TestClient):
    user_data = {
        "name": "María Alejandra",
        "email": "maria.colombia@example.com",
        "password": "Password123!",
        "docType": "CC",
        "docNumber": "1020304050",
        "phone": "+573001112233",
        "addresses": [
            {
                "id": "addr-1",
                "label": "Casa",
                "address": "Calle 10 # 43A - 20, Medellín",
                "isDefaultShipping": True
            }
        ],
        "habeasDataAccepted": True
    }
    
    # Register user with address
    resp = client.post("/api/v1/auth/register", json=user_data)
    assert resp.status_code == 201
    user_res = resp.json()["user"]
    assert user_res["email"] == "maria.colombia@example.com"
    assert len(user_res["addresses"]) == 1
    assert user_res["addresses"][0]["address"] == "Calle 10 # 43A - 20, Medellín"

    # Get profile
    resp = client.get("/api/v1/auth/me/maria.colombia@example.com")
    assert resp.status_code == 200
    assert len(resp.json()["addresses"]) == 1

    # Update profile and addresses
    update_data = {
        "phone": "+573119998877",
        "addresses": [
            {
                "id": "addr-1",
                "label": "Casa",
                "address": "Calle 10 # 43A - 20, Medellín",
                "isDefaultShipping": False
            },
            {
                "id": "addr-2",
                "label": "Oficina",
                "address": "Carrera 43A # 1-50, Medellín",
                "isDefaultShipping": True
            }
        ]
    }
    resp = client.put("/api/v1/auth/profile/maria.colombia@example.com", json=update_data)
    assert resp.status_code == 200
    updated_user = resp.json()["user"]
    assert updated_user["phone"] == "+573119998877"
    assert len(updated_user["addresses"]) == 2
