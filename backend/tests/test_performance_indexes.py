import time
import pytest

def test_catalog_query_latency_under_50ms(client):
    """
    Verifica que las consultas filtradas al catálogo de productos respondan
    en menos de 50 ms utilizando los nuevos índices compuestos de MongoDB.
    """
    start_time = time.perf_counter()
    response = client.get("/api/v1/products/?category=Ropa&is_offer=true")
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert elapsed_ms < 50.0, f"Respuesta de catálogo tomó {elapsed_ms:.2f} ms (supera el límite de 50 ms)"

def test_orders_query_latency_under_50ms(client):
    """
    Verifica que las consultas de pedidos por cliente respondan
    en menos de 50 ms utilizando los nuevos índices compuestos de PostgreSQL.
    """
    start_time = time.perf_counter()
    response = client.get("/api/v1/orders/customer/juan.perez@example.co")
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    
    assert response.status_code == 200
    assert elapsed_ms < 50.0, f"Respuesta de pedidos tomó {elapsed_ms:.2f} ms (supera el límite de 50 ms)"

def test_auction_eval_latency_under_50ms(client):
    """
    Verifica la velocidad del cálculo de subastas inversas C2M (< 50 ms).
    """
    quotes = [
        {"workshopId": "00000000-0000-0000-0000-000000000001", "unitPriceCOP": 45000.0, "productionLeadTimeDays": 3},
        {"workshopId": "00000000-0000-0000-0000-000000000002", "unitPriceCOP": 52000.0, "productionLeadTimeDays": 5}
    ]
    start_time = time.perf_counter()
    response = client.post("/api/v1/auctions/evaluate", json=quotes)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    
    assert response.status_code == 200
    assert elapsed_ms < 50.0, f"Respuesta de subastas tomó {elapsed_ms:.2f} ms (supera el límite de 50 ms)"
