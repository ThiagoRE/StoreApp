import hashlib
import pytest
from app.services.wompi_service import calculate_wompi_signature, verify_wompi_webhook_signature
from app.config import settings

def test_calculate_wompi_signature():
    reference = "REF-TEST123456"
    amount_in_cents = 15000000 # $150,000 COP
    currency = "COP"
    
    # Expected SHA-256 string
    expected_chain = f"{reference}{amount_in_cents}{currency}{settings.WOMPI_INTEGRITY_SECRET}"
    expected_hash = hashlib.sha256(expected_chain.encode("utf-8")).hexdigest()
    
    sig = calculate_wompi_signature(reference, amount_in_cents, currency)
    assert sig == expected_hash
    assert len(sig) == 64

def test_verify_wompi_webhook_signature_valid():
    trans_id = "12345-67890-test"
    status = "APPROVED"
    amount = 5000000
    timestamp = 1723120000
    
    raw_chain = f"{trans_id}{status}{amount}{timestamp}{settings.WOMPI_EVENTS_SECRET}"
    valid_sig = hashlib.sha256(raw_chain.encode("utf-8")).hexdigest()
    
    event_data = {
        "timestamp": timestamp,
        "data": {
            "transaction": {
                "id": trans_id,
                "status": status,
                "amount_in_cents": amount
            }
        }
    }
    
    assert verify_wompi_webhook_signature(event_data, valid_sig) is True
    assert verify_wompi_webhook_signature(event_data, "invalid_signature") is False

def test_payment_init_endpoint_invalid_uuid(client):
    response = client.post(
        "/api/v1/payments/init",
        json={
            "orderId": "invalid-uuid-string",
            "amountInCents": 1000000,
            "currency": "COP",
            "paymentMethod": "PSE"
        }
    )
    assert response.status_code == 400
    assert "ID de pedido inválido" in response.json()["detail"]

def test_wompi_webhook_invalid_signature(client):
    payload = {
        "event": "transaction.updated",
        "data": {
            "transaction": {
                "id": "tx_999",
                "reference": "REF-9999",
                "status": "APPROVED",
                "amount_in_cents": 10000
            }
        }
    }
    response = client.post(
        "/api/v1/payments/wompi-webhook",
        json=payload,
        headers={"X-Signature": "fake_invalid_hmac_signature"}
    )
    assert response.status_code == 401
    assert "Firma criptográfica Wompi X-Signature inválida" in response.json()["detail"]

def test_nequi_push_and_daviplata_otp_services():
    from app.services.wompi_service import process_nequi_push_payment, process_daviplata_otp_payment
    
    neq_res = process_nequi_push_payment("3001234567", "REF-TEST-NEQ", 12000000)
    assert neq_res["status"] == "PENDING_USER_ACCEPTANCE"
    assert neq_res["paymentMethod"] == "NEQUI_PUSH"
    assert "Notificación Push enviada" in neq_res["pushMessage"]
    
    dav_res = process_daviplata_otp_payment("3109876543", "123456", "REF-TEST-DAV", 12000000)
    assert dav_res["status"] == "APPROVED"
    assert dav_res["authorizationCode"].startswith("AUTH-")
    
    dav_invalid = process_daviplata_otp_payment("3109876543", "123", "REF-TEST-DAV", 12000000)
    assert dav_invalid["status"] == "DECLINED"
    assert dav_invalid["reason"] == "INVALID_OTP_FORMAT"

