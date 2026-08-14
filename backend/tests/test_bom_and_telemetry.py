import pytest

def test_bom_explosion_jacket(client):
    payload = {
        "productType": "Chaqueta Oversize Denim C2M",
        "targetUnits": 100
    }
    response = client.post("/api/v1/mes/bom-explosion", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["targetUnits"] == 100
    bom = data["billOfMaterials"]
    assert bom["fabricRequiredMeters"] == 180.0
    assert bom["buttonsCount"] == 600
    assert bom["zippersCount"] == 100
    assert "Fabricato" in bom["fabricType"] or "Denim" in bom["fabricType"]
    assert data["supplierSyncStatus"] == "DISPONIBILIDAD_CONFIRMADA_PROVEEDOR_LOCAL"

def test_bom_explosion_standard_garment(client):
    payload = {
        "productType": "Camiseta Básica Algodón",
        "targetUnits": 50
    }
    response = client.post("/api/v1/mes/bom-explosion", json=payload)
    assert response.status_code == 200
    data = response.json()
    bom = data["billOfMaterials"]
    assert bom["fabricRequiredMeters"] == 60.0
    assert bom["buttonsCount"] == 0
    assert bom["zippersCount"] == 0

def test_qr_telemetry_valid_stations(client):
    stations = ["CORTE", "CONFECCION", "ESTAMPADO", "LAVANDERIA", "EMPAQUE"]
    for idx, station in enumerate(stations):
        payload = {
            "qrCode": "QR-BATCH-2026-001",
            "station": station,
            "operatorId": "OP-MED-45"
        }
        response = client.post("/api/v1/mes/qr-telemetry", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "SUCCESS"
        assert data["station"] == station
        assert data["progressPercent"] == 20 * (idx + 1)

def test_qr_telemetry_invalid_station(client):
    payload = {
        "qrCode": "QR-BATCH-2026-001",
        "station": "ESTACION_INVALIDA",
        "operatorId": "OP-MED-45"
    }
    response = client.post("/api/v1/mes/qr-telemetry", json=payload)
    assert response.status_code == 400
    assert "Estación inválida" in response.json()["detail"]

def test_dynamic_pricing_high_demand(client):
    payload = {
        "productId": "PROD-MED-01",
        "basePriceCOP": 100000.0,
        "currentStockUnits": 10,  # Low stock +5%
        "viewsLast24h": 800       # High demand +10%
    }
    response = client.post("/api/v1/mes/dynamic-pricing", json=payload)
    assert response.status_code == 200
    data = response.json()
    # 1.0 + 0.10 + 0.05 = 1.15 -> Adjusted price 115,000 COP
    assert data["demandFactor"] == 1.15
    assert data["adjustedPriceCOP"] == 115000.0

def test_dynamic_pricing_excess_stock_discount(client):
    payload = {
        "productId": "PROD-MED-02",
        "basePriceCOP": 100000.0,
        "currentStockUnits": 300, # Excess stock -15%
        "viewsLast24h": 100       # Normal views
    }
    response = client.post("/api/v1/mes/dynamic-pricing", json=payload)
    assert response.status_code == 200
    data = response.json()
    # 1.0 - 0.15 = 0.85 -> Adjusted price 85,000 COP
    assert data["demandFactor"] == 0.85
    assert data["adjustedPriceCOP"] == 85000.0
    assert data["appliedDiscountPercent"] == 15.0

def test_payout_settlement_with_quality_bonus(client):
    payload = {
        "workshopId": "W-MED-001",
        "completedOrdersCount": 10,
        "qualityRating": 4.9 # >= 4.8 qualifies for +10% bonus
    }
    response = client.post("/api/v1/mes/payout-settlement", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["qualityBonusApplied"] is True
    # 10 * 85000 * 1.10 = 935,000 COP
    assert data["totalPayoutCOP"] == 935000.0
    assert data["settlementStatus"] == "DISPERSION_PROGRAMADA_BANCARIA"
