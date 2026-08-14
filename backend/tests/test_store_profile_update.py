import pytest
import uuid

def test_update_workshop_profile_success(client):
    unique_id = str(uuid.uuid4())[:8]
    create_payload = {
        "nit": f"900.{unique_id}.111-1",
        "razonSocial": "Confecciones Iniciales S.A.S.",
        "brandName": f"Marca Inicial {unique_id}",
        "brandLogo": "https://example.com/original-logo.png",
        "slogan": "Eslogan Inicial de Prueba",
        "direccion": "Calle 10 # 20 - 30",
        "telefono": "3001112233",
        "email": f"tienda_{unique_id}@inicial.com",
        "city": "Medellín",
        "department": "Antioquia",
        "installedCapacityUnits": 4000
    }

    create_res = client.post("/api/v1/workshops/", json=create_payload)
    assert create_res.status_code == 201
    create_data = create_res.json()
    assert create_data["success"] is True
    workshop_id = create_data["workshopId"]

    # Invocar actualización de perfil
    update_payload = {
        "brandName": f"Marca Actualizada {unique_id}",
        "brandLogo": "https://example.com/updated-logo.png",
        "slogan": "Nuevo Eslogan de Moda Sostenible",
        "direccion": "Avenida El Poblado # 50-10",
        "telefono": "+57 311 999 8877",
        "email": f"tienda_nueva_{unique_id}@actualizado.com",
        "city": "Envigado",
        "department": "Antioquia",
        "installedCapacityUnits": 8500
    }

    update_res = client.put(f"/api/v1/workshops/{workshop_id}", json=update_payload)
    assert update_res.status_code == 200
    res_data = update_res.json()
    assert res_data["success"] is True
    assert "store" in res_data
    store_data = res_data["store"]

    assert store_data["brandName"] == f"Marca Actualizada {unique_id}"
    assert store_data["brandLogo"] == "https://example.com/updated-logo.png"
    assert store_data["slogan"] == "Nuevo Eslogan de Moda Sostenible"
    assert store_data["direccion"] == "Avenida El Poblado # 50-10"
    assert store_data["telefono"] == "+57 311 999 8877"
    assert store_data["email"] == f"tienda_nueva_{unique_id}@actualizado.com"
    assert store_data["city"] == "Envigado"
    assert store_data["installedCapacity"] == 8500

    # Verificar lectura física posterior en base de datos
    get_res = client.get(f"/api/v1/workshops/{workshop_id}")
    assert get_res.status_code == 200
    persisted_store = get_res.json()
    assert persisted_store["brandName"] == f"Marca Actualizada {unique_id}"
    assert persisted_store["slogan"] == "Nuevo Eslogan de Moda Sostenible"
    assert persisted_store["email"] == f"tienda_nueva_{unique_id}@actualizado.com"

def test_update_workshop_email_duplicate_validation(client):
    unique_id1 = str(uuid.uuid4())[:8]
    unique_id2 = str(uuid.uuid4())[:8]

    # Crear tienda 1
    w1_res = client.post("/api/v1/workshops/", json={
        "nit": f"900.{unique_id1}.222-2",
        "razonSocial": "Tienda Uno S.A.S.",
        "brandName": "Tienda Uno",
        "direccion": "Calle 1",
        "telefono": "3001",
        "email": f"tienda1_{unique_id1}@test.com"
    })
    assert w1_res.status_code == 201

    # Crear tienda 2
    w2_res = client.post("/api/v1/workshops/", json={
        "nit": f"900.{unique_id2}.333-3",
        "razonSocial": "Tienda Dos S.A.S.",
        "brandName": "Tienda Dos",
        "direccion": "Calle 2",
        "telefono": "3002",
        "email": f"tienda2_{unique_id2}@test.com"
    })
    assert w2_res.status_code == 201
    w2_id = w2_res.json()["workshopId"]

    # Intentar actualizar correo de tienda 2 al correo existente de tienda 1
    update_res = client.put(f"/api/v1/workshops/{w2_id}", json={
        "email": f"tienda1_{unique_id1}@test.com"
    })
    assert update_res.status_code == 400
    assert "ya pertenece a otra tienda" in update_res.json()["detail"]

def test_update_workshop_nonexistent_id(client):
    fake_id = str(uuid.uuid4())
    update_res = client.put(f"/api/v1/workshops/{fake_id}", json={
        "brandName": "Nombre Fantasma"
    })
    assert update_res.status_code == 404
    assert "no encontrado" in update_res.json()["detail"]

def test_full_store_registration_with_all_profile_fields(client):
    unique_id = str(uuid.uuid4())[:8]
    registration_payload = {
        "nit": f"901.{unique_id}.777-7",
        "razonSocial": f"Novedades & Confecciones {unique_id} S.A.S.",
        "brandName": f"Marca Registrada {unique_id}",
        "brandLogo": "https://example.com/logo-inicial-full.png",
        "slogan": "Calidad e Innovación Desde El Registro Inicial",
        "direccion": "Carrera 43A # 1-50",
        "telefono": "+57 320 888 7766",
        "email": f"registro_full_{unique_id}@tienda.co",
        "password": "PasswordSegura123!",
        "city": "Bucaramanga",
        "department": "Santander",
        "installedCapacityUnits": 9200
    }

    res = client.post("/api/v1/workshops/", json=registration_payload)
    assert res.status_code == 201
    data = res.json()
    assert data["success"] is True
    assert "token" in data
    assert data["token"].startswith("C2M-STORE-TOKEN-")
    assert "store" in data

    store = data["store"]
    assert store["nit"] == f"901.{unique_id}.777-7"
    assert store["razonSocial"] == f"Novedades & Confecciones {unique_id} S.A.S."
    assert store["brandName"] == f"Marca Registrada {unique_id}"
    assert store["brandLogo"] == "https://example.com/logo-inicial-full.png"
    assert store["slogan"] == "Calidad e Innovación Desde El Registro Inicial"
    assert store["direccion"] == "Carrera 43A # 1-50"
    assert store["telefono"] == "+57 320 888 7766"
    assert store["email"] == f"registro_full_{unique_id}@tienda.co"
    assert store["city"] == "Bucaramanga"
    assert store["department"] == "Santander"
    assert store["installedCapacity"] == 9200

    # Auditoría: consultar el taller por su ID retornado para garantizar persistencia física en PostgreSQL
    workshop_id = data["workshopId"]
    get_res = client.get(f"/api/v1/workshops/{workshop_id}")
    assert get_res.status_code == 200
    persisted = get_res.json()
    assert persisted["brandLogo"] == "https://example.com/logo-inicial-full.png"
    assert persisted["slogan"] == "Calidad e Innovación Desde El Registro Inicial"
    assert persisted["city"] == "Bucaramanga"
    assert persisted["department"] == "Santander"
    assert persisted["installedCapacity"] == 9200

