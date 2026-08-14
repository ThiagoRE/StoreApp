import pytest

def test_route_quote_main_city_urgent(client):
    payload = {
        "destinationCity": "Bogotá D.C.",
        "weightKg": 2.5,
        "isUrgent": True
    }
    response = client.post("/api/v1/logistics/route-quote", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "optimalCarrier" in data
    assert data["optimalCarrier"] in ["99minutos", "Mensajeros Urbanos", "Servientrega", "Coordinadora"]
    assert "trackingNumber" in data
    assert any(data["trackingNumber"].startswith(p) for p in ["COL-", "COO-", "SER-", "N99-", "MUR-"])
    assert len(data["allCarrierQuotes"]) == 4

def test_carrier_client_official_guia():
    from app.services.carrier_client import CarrierAPIConnector
    guia = CarrierAPIConnector.generate_official_tracking_guia("Servientrega", "ORD-123")
    assert guia["carrier"] == "Servientrega"
    assert guia["trackingNumber"].startswith("SER-")
    assert guia["barcodeFormat"] == "Code128"
    assert len(guia["trackingEvents"]) > 0


def test_route_quote_empty_city(client):
    payload = {
        "destinationCity": "",
        "weightKg": 1.0
    }
    response = client.post("/api/v1/logistics/route-quote", json=payload)
    assert response.status_code == 400
    assert "Debe especificar la ciudad de destino" in response.json()["detail"]

def test_co2_footprint_green_consolidated(client):
    payload = {
        "originCity": "Medellín",
        "destinationCity": "Bogotá",
        "packageWeightKg": 2.0,
        "isGreenConsolidated": True
    }
    response = client.post("/api/v1/logistics/carbon-footprint", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["isGreenConsolidated"] is True
    assert data["environmentalBadge"] == "Ruta Verde Consolidada 🌿"
    # Base: 420km * 0.12 * 2kg = 100.8g
    # Consolidated 35% savings -> 65.5g emissions, 35.3g savings
    assert data["co2SavingsGrams"] > 0.0
    assert data["co2EmissionsGrams"] < (420.0 * 0.12 * 2.0)

def test_co2_footprint_standard_shipping(client):
    payload = {
        "originCity": "Medellín",
        "destinationCity": "Cali",
        "packageWeightKg": 1.0,
        "isGreenConsolidated": False
    }
    response = client.post("/api/v1/logistics/carbon-footprint", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["isGreenConsolidated"] is False
    assert data["co2SavingsGrams"] == 0.0
    assert data["environmentalBadge"] == "Envío Estándar"
