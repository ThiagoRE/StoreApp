import pytest
from app.services.ip_protection_service import inspect_ip_protection
from app.services.demand_forecast_service import evaluate_automated_reorder_threshold

def test_social_trends_endpoint(client):
    response = client.get("/api/v1/ai/social-trends")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert "keyword" in data[0]
    assert "viralScore" in data[0]

def test_trigger_social_scrape_endpoint(client):
    response = client.post("/api/v1/ai/trigger-social-scrape")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert data["scrapedCount"] > 0
    assert "topTrend" in data


def test_extract_attributes_endpoint(client):
    payload = {
        "description": "Chaqueta oversize denim azul para clima frío de Bogotá",
        "colorHexList": ["#1E293B", "#3B82F6"]
    }
    response = client.post("/api/v1/ai/extract-attributes", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["detectedCut"] == "Oversize / Holgado"
    assert "Bogotá" in data["climateSuitability"]

def test_ip_inspect_approved():
    res = inspect_ip_protection("Chaqueta Original C2M", "https://cdn.test/img1.webp")
    assert res["isBlocked"] is False
    assert res["status"] == "APPROVED_FOR_PUBLICATION"
    assert res["similarityPercentage"] < 85.0

def test_ip_inspect_blocked_threshold():
    res = inspect_ip_protection("Copia de marca patente registrada", "https://cdn.test/img2.webp")
    assert res["isBlocked"] is True
    assert res["status"] == "FLAGGED_FOR_LEGAL_REVIEW"
    assert res["similarityPercentage"] >= 85.0
    assert "bloqueada" in res["message"]

def test_ip_inspect_endpoint(client):
    response = client.post(
        "/api/v1/ai/ip-inspect",
        json={"productName": "Camiseta Replica Patente", "imageUrl": "https://cdn.test/pic.jpg"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["isBlocked"] is True
    assert data["status"] == "FLAGGED_FOR_LEGAL_REVIEW"

def test_demand_forecast_endpoint(client):
    response = client.get("/api/v1/ai/demand-forecast/SKU-MED-101")
    assert response.status_code == 200
    data = response.json()
    assert data["skuId"] == "SKU-MED-101"
    assert len(data["forecastNext7Days"]) == 7
    assert data["modelEnsemble"] == "Facebook Prophet + LSTM Neural Net"

def test_auto_reorder_threshold_service():
    # Performance score high (e.g. 5.0% conv, 10.0% CTR, 15.0% cart) -> Trigger mass production
    res_high = evaluate_automated_reorder_threshold(
        sku_id="SKU-PILOT-01",
        conversion_rate=0.05,
        ctr_rate=0.10,
        cart_add_rate=0.15
    )
    assert res_high["triggerMassProduction"] is True
    assert res_high["recommendedMassUnits"] == 500
    assert res_high["status"] == "ORDEN_PRODUCCION_AUTOMATICA_DISPARADA"

    # Performance score low -> Stay in pilot observation
    res_low = evaluate_automated_reorder_threshold(
        sku_id="SKU-PILOT-02",
        conversion_rate=0.01,
        ctr_rate=0.02,
        cart_add_rate=0.02
    )
    assert res_low["triggerMassProduction"] is False
    assert res_low["recommendedMassUnits"] == 0
    assert res_low["status"] == "EN_OBSERVACION_PILOTO"

def test_auto_reorder_check_endpoint(client):
    payload = {
        "skuId": "SKU-TEST-99",
        "conversionRate": 0.06,
        "ctrRate": 0.09,
        "cartAddRate": 0.14
    }
    response = client.post("/api/v1/ai/auto-reorder-check", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["triggerMassProduction"] is True
    assert data["recommendedMassUnits"] == 500

def test_holt_winters_confidence_intervals():
    from app.services.demand_forecast_service import forecast_demand_prophet_lstm
    res = forecast_demand_prophet_lstm("SKU-HOLT-WIN", [10, 20, 30, 45, 60, 85, 120])
    assert "confidenceIntervalLower95" in res
    assert "confidenceIntervalUpper95" in res
    assert len(res["confidenceIntervalLower95"]) == 7
    assert len(res["confidenceIntervalUpper95"]) == 7
    assert res["projectedWeeklyDemand"] > 0
    assert res["rmseError"] >= 0.0

