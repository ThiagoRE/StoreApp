import pytest
from app.controllers.auction_controller import calculate_c2m_auction_score

def test_calculate_c2m_auction_score_logic():
    # Lower price, high quality, short lead time, high ESG -> Should score high (~100)
    score_best = calculate_c2m_auction_score(
        unit_price=45000,
        min_price=45000,
        max_price=65000,
        quality_score=5.0,
        lead_time_days=3,
        max_lead_time=10,
        esg_score=100.0
    )
    
    # Higher price, lower quality, long lead time, lower ESG -> Should score lower
    score_worse = calculate_c2m_auction_score(
        unit_price=65000,
        min_price=45000,
        max_price=65000,
        quality_score=3.5,
        lead_time_days=10,
        max_lead_time=10,
        esg_score=70.0
    )
    
    assert score_best > score_worse
    assert score_best > 90.0
    assert score_worse < 50.0

def test_evaluate_reverse_auction_endpoint(client):
    quotes = [
        {
            "workshopId": "00000000-0000-0000-0000-000000000001",
            "unitPriceCOP": 48000.0,
            "productionLeadTimeDays": 4,
            "minBatchUnits": 50,
            "maxBatchUnits": 200
        },
        {
            "workshopId": "00000000-0000-0000-0000-000000000002",
            "unitPriceCOP": 62000.0,
            "productionLeadTimeDays": 8,
            "minBatchUnits": 50,
            "maxBatchUnits": 200
        }
    ]
    
    response = client.post("/api/v1/auctions/evaluate", json=quotes)
    assert response.status_code == 200
    
    data = response.json()
    assert len(data) == 2
    # Ranked by score descending
    assert data[0]["finalScore"] >= data[1]["finalScore"]
    assert data[0]["unitPriceCOP"] == 48000.0
    # Sum of impression shares should equal 100%
    total_share = sum(item["impressionSharePercent"] for item in data)
    assert pytest.approx(total_share, 0.5) == 100.0

def test_evaluate_reverse_auction_empty_quotes(client):
    response = client.post("/api/v1/auctions/evaluate", json=[])
    assert response.status_code == 400
    assert "Debe proporcionar al menos una cotización" in response.json()["detail"]
