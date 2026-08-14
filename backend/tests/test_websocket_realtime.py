import pytest
import json
from fastapi.testclient import TestClient
from app.main import app
from app.websocket_manager import ws_manager

@pytest.fixture
def client():
    return TestClient(app)

def test_websocket_connection_and_ping(client: TestClient):
    with client.websocket_connect("/api/v1/ws/test_client_001") as websocket:
        # Enviar ping
        websocket.send_json({"action": "ping"})
        data = websocket.receive_json()
        assert data["type"] == "PONG"

def test_websocket_room_subscription(client: TestClient):
    with client.websocket_connect("/api/v1/ws/test_client_002") as websocket:
        # Suscribir a sala de subastas
        websocket.send_json({"action": "subscribe", "room": "auctions_c2m"})
        data = websocket.receive_json()
        assert data["type"] == "SUBSCRIBED"
        assert data["room"] == "auctions_c2m"
        assert data["status"] == "SUCCESS"

def test_websocket_broadcast_on_auction_evaluate(client: TestClient):
    with client.websocket_connect("/api/v1/ws/test_client_003") as websocket:
        # Evaluar una subasta vía REST
        payload = [
            {
                "workshopId": "ws_bogota_01",
                "unitPriceCOP": 45000,
                "productionLeadTimeDays": 5,
                "minBatchUnits": 50,
                "maxBatchUnits": 500
            },
            {
                "workshopId": "ws_medellin_02",
                "unitPriceCOP": 42000,
                "productionLeadTimeDays": 7,
                "minBatchUnits": 50,
                "maxBatchUnits": 500
            }
        ]
        resp = client.post("/api/v1/auctions/evaluate", json=payload)
        assert resp.status_code == 200
        
        # Verificar recepción de evento AUCTION_RANKING_UPDATED por WebSocket
        ws_msg = websocket.receive_json()
        assert ws_msg["type"] == "AUCTION_RANKING_UPDATED"
        assert isinstance(ws_msg["data"], list)
        assert len(ws_msg["data"]) == 2

def test_websocket_broadcast_on_qr_telemetry(client: TestClient):
    with client.websocket_connect("/api/v1/ws/test_client_004") as websocket:
        # Enviar escaneo de telemetría QR vía REST
        payload = {
            "qrCode": "QR-CHAQUETA-DENIM-9988",
            "station": "CONFECCION",
            "operatorId": "OP-JUAN-33"
        }
        resp = client.post("/api/v1/mes/qr-telemetry", json=payload)
        assert resp.status_code == 200
        
        # Verificar recepción de evento MES_TELEMETRY_SCAN por WebSocket
        ws_msg = websocket.receive_json()
        assert ws_msg["type"] == "MES_TELEMETRY_SCAN"
        assert ws_msg["data"]["station"] == "CONFECCION"
        assert ws_msg["data"]["progressPercent"] == 40
