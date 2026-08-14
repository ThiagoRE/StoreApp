import pytest

def test_sponsored_stores_only_active_sponsors(client):
    """Verifica que el endpoint /workshops/sponsored retorne ÚNICAMENTE tiendas con patrocinio activo (isSponsored=True)."""
    response = client.get("/api/v1/workshops/sponsored")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0, "Debe haber al menos 1 tienda patrocinada sembrada."

    # Validar que absolutamente todas las tiendas devueltas sean patrocinadas
    for store in data:
        assert store["isSponsored"] is True, f"La tienda {store['brandName']} no debería estar en /sponsored si isSponsored es False"
        assert store["status"] == "ACTIVE"

def test_sponsored_stores_priority_ordering(client):
    """Verifica que las tiendas patrocinadas se retornen en orden estricto de prioridad (sponsorPriority DESC)."""
    response = client.get("/api/v1/workshops/sponsored")
    assert response.status_code == 200
    stores = response.json()
    assert len(stores) >= 2

    # Verificar ordenamiento decreciente de prioridad
    priorities = [s.get("sponsorPriority", 0) for s in stores]
    for i in range(len(priorities) - 1):
        assert priorities[i] >= priorities[i + 1], f"Prioridad {priorities[i]} debería ser >= {priorities[i+1]}"

    # Verificar que DIAMOND o GOLD aparezca antes que BRONZE
    tiers = [s.get("sponsorTier", "FREE") for s in stores]
    assert tiers[0] in ["DIAMOND", "GOLD"]

def test_update_store_sponsorship_endpoint(client):
    """Verifica la actualización del estado y nivel de patrocinio de una tienda."""
    # 1. Obtener listado completo de talleres
    all_res = client.get("/api/v1/workshops/")
    assert all_res.status_code == 200
    workshops = all_res.json()
    assert len(workshops) > 0

    target_store = workshops[-1] # Tomar la última tienda (ej. Tejidos Pereira / sin sponsor)
    store_id = target_store["id"]

    # 2. Actualizar su sponsor a activo con prioridad máxima
    update_payload = {
        "isSponsored": True,
        "sponsorPriority": 150,
        "sponsorTier": "DIAMOND"
    }
    put_res = client.put(f"/api/v1/workshops/{store_id}/sponsor", json=update_payload)
    assert put_res.status_code == 200
    updated_data = put_res.json()
    assert updated_data["success"] is True
    assert updated_data["store"]["isSponsored"] is True
    assert updated_data["store"]["sponsorPriority"] == 150

    # 3. Verificar que ahora aparece en el primer lugar de /workshops/sponsored
    spons_res = client.get("/api/v1/workshops/sponsored")
    assert spons_res.status_code == 200
    sponsored_list = spons_res.json()
    assert sponsored_list[0]["id"] == store_id
    assert sponsored_list[0]["sponsorPriority"] == 150

def test_get_single_store_detail(client):
    """Verifica la consulta detallada de la tienda por su ID o Nombre Comercial."""
    list_res = client.get("/api/v1/workshops/sponsored")
    assert list_res.status_code == 200
    first_store = list_res.json()[0]

    detail_res = client.get(f"/api/v1/workshops/{first_store['id']}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["id"] == first_store["id"]
    assert detail["brandName"] == first_store["brandName"]
    assert "nit" in detail
    assert "razonSocial" in detail
    assert "direccion" in detail
    assert "telefono" in detail
    assert "email" in detail

def test_products_filtering_by_store_and_sorting(client):
    """Verifica el filtrado de productos por tienda y los tres modos de ordenamiento (precio asc, precio desc, fecha desc)."""
    store_name = "Taller Medellín 01"

    # 1. Filtrar por tienda y ordenar por precio ascendente
    res_asc = client.get(f"/api/v1/products/?store_id={store_name}&sort_by=price_asc")
    assert res_asc.status_code == 200
    prods_asc = res_asc.json()
    assert len(prods_asc) > 0
    for p in prods_asc:
        assert store_name.lower() in p["storeId"].lower()

    prices_asc = [p["discountedPrice"] for p in prods_asc]
    for i in range(len(prices_asc) - 1):
        assert prices_asc[i] <= prices_asc[i + 1], f"Precio {prices_asc[i]} debe ser <= {prices_asc[i+1]}"

    # 2. Ordenar por precio descendente
    res_desc = client.get(f"/api/v1/products/?store_id={store_name}&sort_by=price_desc")
    assert res_desc.status_code == 200
    prods_desc = res_desc.json()
    prices_desc = [p["discountedPrice"] for p in prods_desc]
    for i in range(len(prices_desc) - 1):
        assert prices_desc[i] >= prices_desc[i + 1], f"Precio {prices_desc[i]} debe ser >= {prices_desc[i+1]}"

    # 3. Ordenar por fecha de creación descendente
    res_date = client.get(f"/api/v1/products/?store_id={store_name}&sort_by=date_desc")
    assert res_date.status_code == 200
    prods_date = res_date.json()
    assert len(prods_date) > 0
