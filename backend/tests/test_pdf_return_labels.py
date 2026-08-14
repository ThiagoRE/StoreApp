import pytest
from app.services.pdf_label_service import generate_return_shipping_pdf

def test_pdf_label_generator_service():
    pdf_bytes = generate_return_shipping_pdf(
        order_id="ORD-TEST-999",
        carrier="Coordinadora",
        customer_name="María Rodríguez",
        customer_address="Calle 50 # 20-30, Medellín",
        workshop_name="Taller Confección Bogotá"
    )
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 500
    # PDF header signature check (%PDF-)
    assert pdf_bytes.startswith(b"%PDF-")

def test_return_label_endpoint(client):
    payload = {
        "orderId": "ORD-5555",
        "carrier": "Servientrega",
        "customerName": "Carlos Gómez",
        "customerAddress": "Carrera 15 # 80-10, Bogotá D.C.",
        "workshopName": "Taller Confección Satélite Medellín"
    }
    response = client.post("/api/v1/logistics/return-label", json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "guia_devolucion_ORD-5555.pdf" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF-")
