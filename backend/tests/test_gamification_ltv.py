import pytest

def test_spin_wheel_standard_ltv(client):
    payload = {
        "userId": "user-test-std-101",
        "customerLtvCOP": 150000.0
    }
    response = client.post("/api/v1/promotions/spin-wheel", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["isVipTier"] is False
    reward = data["reward"]
    assert "couponCode" in reward
    assert reward["isVipTier"] is False

def test_spin_wheel_vip_ltv(client):
    payload = {
        "userId": "user-test-vip-999",
        "customerLtvCOP": 750000.0
    }
    response = client.post("/api/v1/promotions/spin-wheel", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["isVipTier"] is True
    reward = data["reward"]
    assert reward["isVipTier"] is True
    assert reward["couponCode"].startswith("VIP-") or reward["couponCode"].startswith("CASH-") or reward["couponCode"].startswith("FREESHIP-")

def test_list_my_rewards(client):
    response = client.get("/api/v1/promotions/my-rewards/user-test-vip-999")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
