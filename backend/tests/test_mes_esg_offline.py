import pytest

def test_workshift_labor_cost_minute_audit(client):
    payload = {
        "workshopId": "W-MED-101",
        "operatorId": "OP-789",
        "shiftHours": 8.0,
        "costPerMinuteCOP": 500.0,
        "unitsCompleted": 20
    }
    response = client.post("/api/v1/mes/workshifts", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["totalWorkMinutes"] == 480.0
    # 480 mins * 500 COP = 240,000 COP
    assert data["totalLaborCostCOP"] == 240000.0
    # 240,000 / 20 units = 12,000 COP per unit
    assert data["costPerUnitCOP"] == 12000.0
    assert data["auditStatus"] == "CONFORME_LEY_LABORAL_COLOMBIA"

def test_esg_audit_metrics_score_calculation(client):
    payload = {
        "workshopId": "W-BOG-202",
        "energyKwh": 110.0,            # +5 pts
        "waterUsageLiters": 300.0,
        "fairWageCertified": True,      # +15 pts
        "recycledFabricPercent": 40.0   # +10 pts
    }
    response = client.post("/api/v1/mes/esg-audit", json=payload)
    assert response.status_code == 200
    data = response.json()
    # 70 + 15 + 10 + 5 = 100
    assert data["overallESGScore"] == 100.0
    assert data["esgBadge"] == "Taller Certificado Sostenible ESG 🌿"
    assert data["fairWageCertified"] is True

def test_esg_audit_standard_compliance(client):
    payload = {
        "workshopId": "W-CALI-303",
        "energyKwh": 200.0,
        "waterUsageLiters": 800.0,
        "fairWageCertified": False,
        "recycledFabricPercent": 10.0
    }
    response = client.post("/api/v1/mes/esg-audit", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["overallESGScore"] == 70.0
    assert data["esgBadge"] == "Taller Cumplimiento Estándar"
