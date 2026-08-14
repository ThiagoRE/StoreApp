import json
import pytest
from app.database import call_sp, init_stored_procedures
from tests.conftest import TestingSessionLocal

@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_stored_procedure_compilation(db_session):
    """Verifica que todos los Stored Procedures compilen correctamente."""
    init_stored_procedures(db_session)
    assert True

def test_sp_user_register_and_get(db_session):
    """Prueba de registro y obtención de perfil mediante Stored Procedures."""
    reg_res = call_sp(
        db_session,
        "SELECT sp_user_register(:email, :password_hash, :full_name, :doc_type, :doc_number, :phone, :addresses::jsonb, :habeas_accepted)",
        {
            "email": "sp_user_test@c2m.co",
            "password_hash": "ef797c8118f02dfb649607dd5d3f8c7623048c9c063d532cc95c5ed7a898a64f",
            "full_name": "Cliente Stored Procedure",
            "doc_type": "CC",
            "doc_number": "10987654321",
            "phone": "3001234567",
            "addresses": json.dumps([{"label": "Casa", "address": "Calle 10 # 20-30"}]),
            "habeas_accepted": True
        }
    )
    assert reg_res is not None
    assert reg_res.get("success") is True
    assert reg_res["user"]["email"] == "sp_user_test@c2m.co"

    profile_res = call_sp(
        db_session,
        "SELECT sp_user_get_profile(:email)",
        {"email": "sp_user_test@c2m.co"}
    )
    assert profile_res is not None
    assert profile_res.get("success") is True
    assert profile_res["name"] == "Cliente Stored Procedure"

def test_sp_workshop_create_and_list(db_session):
    """Prueba de creación y listado de talleres mediante Stored Procedures."""
    create_res = call_sp(
        db_session,
        """SELECT sp_workshop_create(
            :nit, :razon_social, :brand_name, :brand_logo, :slogan, :direccion, :telefono, :email,
            :password_hash, :city, :department, :installed_capacity, :is_sponsored, :sponsor_priority, :sponsor_tier
        )""",
        {
            "nit": "900999888-1",
            "razon_social": "Taller SP SAS",
            "brand_name": "Moda SP Colombia",
            "brand_logo": "https://cdn.c2m.co/logo_sp.png",
            "slogan": "Calidad en SP",
            "direccion": "Carrera 43A # 1-50",
            "telefono": "6044445566",
            "email": "contacto@taller-sp.com",
            "password_hash": "ef797c8118f02dfb649607dd5d3f8c7623048c9c063d532cc95c5ed7a898a64f",
            "city": "Medellín",
            "department": "Antioquia",
            "installed_capacity": 8000,
            "is_sponsored": True,
            "sponsor_priority": 10,
            "sponsor_tier": "PLATINUM"
        }
    )
    assert create_res is not None
    assert create_res.get("success") is True

    sponsored_list = call_sp(db_session, "SELECT sp_workshop_list_sponsored()")
    assert isinstance(sponsored_list, list)
    assert len(sponsored_list) > 0
    assert any(w["brandName"] == "Moda SP Colombia" for w in sponsored_list)

def test_sp_order_create_composite(db_session):
    """Prueba de creación de orden compuesta e ítems en transacción atómica SP."""
    items = [
        {
            "productId": "MONGO-ITEM-001",
            "description": "Chaqueta Denim C2M SP",
            "image": "https://cdn.c2m.co/denim.jpg",
            "size": "M",
            "quantity": 2,
            "price": 150000.0
        }
    ]
    order_res = call_sp(
        db_session,
        """SELECT sp_order_create(
            :customer_email, :customer_name, :shipping_address, :city, :carrier, :total_amount, :items_json::jsonb
        )""",
        {
            "customer_email": "sp_order_client@c2m.co",
            "customer_name": "Juan Perez SP",
            "shipping_address": "Calle 50 # 70-10",
            "city": "Bogotá D.C.",
            "carrier": "Servientrega",
            "total_amount": 300000.0,
            "items_json": json.dumps(items)
        }
    )
    assert order_res is not None
    assert order_res.get("success") is True
    assert order_res["status"] == "Pendiente"
    assert "orderId" in order_res

    # Consultar detalle
    order_detail = call_sp(
        db_session,
        "SELECT sp_order_get_by_id(:id)",
        {"id": order_res["orderId"]}
    )
    assert order_detail is not None
    assert order_detail.get("success") is True
    assert len(order_detail["order"]["items"]) == 1
    assert order_detail["order"]["items"][0]["productId"] == "MONGO-ITEM-001"

def test_sp_payment_orchestration(db_session):
    """Prueba de orquestación atómica de pago Daviplata OTP y actualización de estado de orden."""
    order_res = call_sp(
        db_session,
        """SELECT sp_order_create(
            :customer_email, :customer_name, :shipping_address, :city, :carrier, :total_amount, :items_json::jsonb
        )""",
        {
            "customer_email": "daviplata_user@c2m.co",
            "customer_name": "Cliente Daviplata",
            "shipping_address": "Calle 80 # 10-20",
            "city": "Cali",
            "carrier": "99minutos",
            "total_amount": 120000.0,
            "items_json": json.dumps([{"productId": "PROD-100", "description": "Camiseta", "size": "L", "quantity": 1, "price": 120000.0}])
        }
    )
    order_id = order_res["orderId"]

    pay_res = call_sp(
        db_session,
        "SELECT sp_payment_process_daviplata(:order_id, :amount, :reference, :tx_id, :signature)",
        {
            "order_id": order_id,
            "amount": 12000000,
            "reference": "REF-DAV-TEST-001",
            "tx_id": "DAV-TX-9999",
            "signature": "signature_test_hash"
        }
    )
    assert pay_res is not None
    assert pay_res.get("success") is True

    # Verificar que el pedido pasó automáticamente a 'Facturado'
    order_detail = call_sp(db_session, "SELECT sp_order_get_by_id(:id)", {"id": order_id})
    assert order_detail["order"]["status"] == "Facturado"
