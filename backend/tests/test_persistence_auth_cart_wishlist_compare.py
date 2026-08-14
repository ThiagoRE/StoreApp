import pytest
from fastapi.testclient import TestClient
from tests.conftest import TestingSessionLocal
from app.database import call_sp

def test_customer_registration_and_persistence_sql(client: TestClient):
    """
    Prueba el registro de un cliente y valida que sus datos (email, password_hash, habeas data, direcciones)
    se persistan correctamente en PostgreSQL mediante Stored Procedures.
    """
    customer_payload = {
        "name": "Carlos Eduardo Restrepo",
        "email": "carlos.restrepo@example.com",
        "password": "SecurePassword123!",
        "docType": "CC",
        "docNumber": "71234567",
        "phone": "+573104445566",
        "addresses": [
            {
                "id": "addr-carlos-1",
                "label": "Apartamento",
                "address": "Carrera 70 # 45-12, Medellín",
                "isDefaultShipping": True
            }
        ],
        "habeasDataAccepted": True
    }

    # 1. Registrar usuario
    response = client.post("/api/v1/auth/register", json=customer_payload)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["success"] is True
    assert "token" in res_data
    assert res_data["user"]["email"] == "carlos.restrepo@example.com"
    assert res_data["user"]["role"] == "CUSTOMER"

    # 2. Verificar persistencia directa en PostgreSQL mediante Stored Procedure sp_user_get_profile
    db = TestingSessionLocal()
    user_sp = call_sp(db, "SELECT sp_user_get_profile(:email)", {"email": "carlos.restrepo@example.com"})
    assert user_sp is not None
    assert user_sp.get("success") is True
    assert user_sp["name"] == "Carlos Eduardo Restrepo"
    assert user_sp["docNumber"] == "71234567"
    assert user_sp["habeasDataAccepted"] is True
    assert len(user_sp["addresses"]) == 1
    assert user_sp["addresses"][0]["label"] == "Apartamento"
    db.close()

    # 3. Intentar registrar de nuevo el mismo correo (debe retornar HTTP 400)
    dup_response = client.post("/api/v1/auth/register", json=customer_payload)
    assert dup_response.status_code == 400
    assert "ya se encuentra registrado" in dup_response.json()["detail"]

def test_customer_login_sql(client: TestClient):
    """
    Prueba el inicio de sesión de un cliente verificando hash de contraseña en PostgreSQL mediante Stored Procedure.
    """
    login_payload = {
        "email": "carlos.restrepo@example.com",
        "password": "SecurePassword123!"
    }
    response = client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["success"] is True
    assert res_data["user"]["email"] == "carlos.restrepo@example.com"

    bad_pass_payload = {
        "email": "carlos.restrepo@example.com",
        "password": "WrongPassword!"
    }
    bad_res = client.post("/api/v1/auth/login", json=bad_pass_payload)
    assert bad_res.status_code == 401
    assert "Contraseña incorrecta" in bad_res.json()["detail"]

    unknown_payload = {
        "email": "noexist@example.com",
        "password": "SomePassword123!"
    }
    unknown_res = client.post("/api/v1/auth/login", json=unknown_payload)
    assert unknown_res.status_code == 401

def test_customer_profile_and_addresses_sql(client: TestClient):
    """
    Prueba la consulta y actualización de perfil y direcciones de envío del cliente en PostgreSQL mediante SP.
    """
    email = "carlos.restrepo@example.com"

    get_res = client.get(f"/api/v1/auth/me/{email}")
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "Carlos Eduardo Restrepo"

    update_payload = {
        "phone": "+573209998877",
        "addresses": [
            {
                "id": "addr-carlos-1",
                "label": "Apartamento",
                "address": "Carrera 70 # 45-12, Medellín",
                "isDefaultShipping": False
            },
            {
                "id": "addr-carlos-2",
                "label": "Oficina Centro",
                "address": "Calle 50 # 51-20, Medellín",
                "isDefaultShipping": True
            }
        ]
    }
    put_res = client.put(f"/api/v1/auth/profile/{email}", json=update_payload)
    assert put_res.status_code == 200
    updated_user = put_res.json()["user"]
    assert updated_user["phone"] == "+573209998877"
    assert len(updated_user["addresses"]) == 2

    # Verificar en PostgreSQL mediante Stored Procedure
    db = TestingSessionLocal()
    user_sp = call_sp(db, "SELECT sp_user_get_profile(:email)", {"email": email})
    assert user_sp["phone"] == "+573209998877"
    assert len(user_sp["addresses"]) == 2
    db.close()

def test_store_registration_and_persistence_sql(client: TestClient):
    """
    Prueba el registro de una tienda / taller confeccionista en PostgreSQL mediante Stored Procedure.
    """
    store_payload = {
        "nit": "901999888-1",
        "razonSocial": "Confecciones Moda Colombia S.A.S.",
        "brandName": "ModaCol Studio",
        "brandLogo": "/cdn/uploads/modacol_logo.png",
        "slogan": "Calidad Textil de Exportación",
        "direccion": "Calle 30 # 65-10, Medellín",
        "telefono": "+576044445566",
        "email": "contacto@modacolstudio.com",
        "password": "StoreSecretKey2026!",
        "city": "Medellín",
        "department": "Antioquia",
        "installedCapacityUnits": 12000
    }

    response = client.post("/api/v1/workshops/", json=store_payload)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["success"] is True
    assert res_data["nit"] == "901999888-1"
    assert res_data["brandName"] == "ModaCol Studio"

    # Verificar persistencia mediante Stored Procedure sp_workshop_get_by_id_or_nit_or_brand
    db = TestingSessionLocal()
    store_sp = call_sp(db, "SELECT sp_workshop_get_by_id_or_nit_or_brand(:search)", {"search": "901999888-1"})
    assert store_sp is not None
    assert store_sp.get("success") is True
    assert store_sp["store"]["razonSocial"] == "Confecciones Moda Colombia S.A.S."
    assert store_sp["store"]["email"] == "contacto@modacolstudio.com"
    assert store_sp["store"]["installedCapacity"] == 12000
    db.close()

    dup_res = client.post("/api/v1/workshops/", json=store_payload)
    assert dup_res.status_code == 400

def test_store_login_sql(client: TestClient):
    """
    Prueba el inicio de sesión de tiendas por NIT o correo electrónico mediante Stored Procedure.
    """
    login_nit_payload = {
        "nitOrEmail": "901999888-1",
        "password": "StoreSecretKey2026!"
    }
    response_nit = client.post("/api/v1/workshops/login", json=login_nit_payload)
    assert response_nit.status_code == 200
    assert response_nit.json()["success"] is True
    assert response_nit.json()["store"]["brandName"] == "ModaCol Studio"

    login_email_payload = {
        "nitOrEmail": "contacto@modacolstudio.com",
        "password": "StoreSecretKey2026!"
    }
    response_email = client.post("/api/v1/workshops/login", json=login_email_payload)
    assert response_email.status_code == 200
    assert response_email.json()["success"] is True

    bad_pass_payload = {
        "nitOrEmail": "901999888-1",
        "password": "WrongStorePassword"
    }
    bad_res = client.post("/api/v1/workshops/login", json=bad_pass_payload)
    assert bad_res.status_code == 401
    assert "Contraseña incorrecta" in bad_res.json()["detail"]

    unknown_res = client.post("/api/v1/workshops/login", json={"nitOrEmail": "000000000-0", "password": "pass"})
    assert unknown_res.status_code == 401

def test_cart_persistence_mongodb(client: TestClient):
    user_id = "user_cart_persist_101"

    get_res = client.get(f"/api/v1/cart/{user_id}")
    assert get_res.status_code == 200
    assert get_res.json()["userId"] == user_id
    assert get_res.json()["items"] == []

    cart_items = [
        {"productId": "prod_pantalon_01", "size": "32", "quantity": 2},
        {"productId": "prod_camiseta_02", "size": "L", "quantity": 1}
    ]
    sync_res = client.post(f"/api/v1/cart/{user_id}", json={"items": cart_items})
    assert sync_res.status_code == 200
    data = sync_res.json()
    assert len(data["items"]) == 2

    add_item = {"productId": "prod_pantalon_01", "size": "32", "quantity": 3}
    item_res = client.post(f"/api/v1/cart/{user_id}/item", json=add_item)
    assert item_res.status_code == 200
    updated_items = item_res.json()["items"]
    target_item = next(i for i in updated_items if i["productId"] == "prod_pantalon_01" and i["size"] == "32")
    assert target_item["quantity"] == 5

    clear_res = client.delete(f"/api/v1/cart/{user_id}")
    assert clear_res.status_code == 200

    check_res = client.get(f"/api/v1/cart/{user_id}")
    assert check_res.json()["items"] == []

def test_wishlist_persistence_mongodb(client: TestClient):
    user_id = "user_wishlist_persist_202"

    get_res = client.get(f"/api/v1/wishlist/{user_id}")
    assert get_res.status_code == 200
    assert get_res.json()["productIds"] == []

    toggle1 = client.post(f"/api/v1/wishlist/{user_id}/toggle", json={"productId": "p_fav_01"})
    assert toggle1.status_code == 200
    assert "p_fav_01" in toggle1.json()["productIds"]

    toggle2 = client.post(f"/api/v1/wishlist/{user_id}/toggle", json={"productId": "p_fav_01"})
    assert toggle2.status_code == 200
    assert "p_fav_01" not in toggle2.json()["productIds"]

    sync_res = client.put(f"/api/v1/wishlist/{user_id}", json={"productIds": ["p_fav_01", "p_fav_02", "p_fav_03"]})
    assert sync_res.status_code == 200
    assert len(sync_res.json()["productIds"]) == 3

    clear_res = client.delete(f"/api/v1/wishlist/{user_id}")
    assert clear_res.status_code == 200

    check_res = client.get(f"/api/v1/wishlist/{user_id}")
    assert check_res.json()["productIds"] == []

def test_compare_persistence_mongodb(client: TestClient):
    user_id = "user_compare_persist_303"

    get_res = client.get(f"/api/v1/compare/{user_id}")
    assert get_res.status_code == 200
    assert get_res.json()["productIds"] == []

    toggle1 = client.post(f"/api/v1/compare/{user_id}/toggle", json={"productId": "p_comp_A"})
    assert toggle1.status_code == 200
    assert "p_comp_A" in toggle1.json()["productIds"]

    toggle2 = client.post(f"/api/v1/compare/{user_id}/toggle", json={"productId": "p_comp_A"})
    assert toggle2.status_code == 200
    assert "p_comp_A" not in toggle2.json()["productIds"]

    sync_res = client.post(f"/api/v1/compare/{user_id}", json={"productIds": ["p_comp_A", "p_comp_B"]})
    assert sync_res.status_code == 200
    assert sync_res.json()["productIds"] == ["p_comp_A", "p_comp_B"]

    clear_res = client.delete(f"/api/v1/compare/{user_id}")
    assert clear_res.status_code == 200

    check_res = client.get(f"/api/v1/compare/{user_id}")
    assert check_res.json()["productIds"] == []
