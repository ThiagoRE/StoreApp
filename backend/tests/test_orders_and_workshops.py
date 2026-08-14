import pytest

def test_workshops_list_endpoint(client):
    response = client.get("/api/v1/workshops/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    if len(data) > 0:
        assert "nit" in data[0]
        assert "brandName" in data[0]
        assert "qualityScore" in data[0]

def test_create_workshop_duplicate_nit(client):
    payload = {
        "nit": "901.999.888-9",
        "razonSocial": "Taller Confección Duplicate NIT",
        "brandName": "Marca Test",
        "direccion": "Calle 10 # 40-20",
        "telefono": "3001234567",
        "email": "test@taller.co"
    }
    response1 = client.post("/api/v1/workshops/", json=payload)
    if response1.status_code == 201:
        response2 = client.post("/api/v1/workshops/", json=payload)
        assert response2.status_code == 400
        assert "ya se encuentra registrado" in response2.json()["detail"]

def test_list_products_catalog(client):
    response = client.get("/api/v1/products/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_list_products_offers(client):
    response = client.get("/api/v1/products/offers")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_list_products_new_arrivals(client):
    response = client.get("/api/v1/products/new-arrivals")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_get_product_invalid_id(client):
    response = client.get("/api/v1/products/invalid-object-id")
    assert response.status_code == 400
    assert "ID de producto inválido" in response.json()["detail"]

def test_create_order_flow(client):
    order_payload = {
        "customerName": "Juan Pérez",
        "customerEmail": "juan.perez@example.co",
        "shippingAddress": "Carrera 7 # 32-16, Apt 402",
        "city": "Bogotá D.C.",
        "carrier": "Servientrega",
        "totalAmount": 180000.0,
        "items": [
            {
                "productId": "60f7b1b2f1a2b3c4d5e6f7a8",
                "description": "Chaqueta Oversize C2M",
                "size": "M",
                "quantity": 1,
                "price": 180000.0
            }
        ]
    }
    create_res = client.post("/api/v1/orders/", json=order_payload)
    assert create_res.status_code == 201
    order_data = create_res.json()
    assert order_data["success"] is True
    order_id = order_data["orderId"]
    assert order_data["trackingNumber"].startswith("COL-")

    # Fetch order by ID
    get_res = client.get(f"/api/v1/orders/{order_id}")
    assert get_res.status_code == 200
    assert get_res.json()["customerEmail"] == "juan.perez@example.co"

    # List orders for customer email
    cust_res = client.get("/api/v1/orders/customer/juan.perez@example.co")
    assert cust_res.status_code == 200
    assert len(cust_res.json()) >= 1

    # Update order status
    patch_res = client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "En Fabricación"})
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "En Fabricación"

    # Init Wompi payment for this valid order ID
    pay_res = client.post(
        "/api/v1/payments/init",
        json={
            "orderId": order_id,
            "amountInCents": 18000000,
            "currency": "COP",
            "paymentMethod": "PSE"
        }
    )
    assert pay_res.status_code == 200
    pay_data = pay_res.json()
    assert pay_data["success"] is True
    assert "signature" in pay_data
    assert "reference" in pay_data
