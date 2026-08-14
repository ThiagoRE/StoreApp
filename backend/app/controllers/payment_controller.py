import uuid
import json
from typing import Dict, Any
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db, call_sp
from app.services.wompi_service import (
    calculate_wompi_signature,
    verify_wompi_webhook_signature,
    process_nequi_push_payment,
    process_daviplata_otp_payment
)

router = APIRouter(prefix="/payments", tags=["Wompi Payments & Webhooks (Colombia SP)"])

class InitPaymentSchema(BaseModel):
    orderId: str
    amountInCents: int
    currency: str = "COP"
    paymentMethod: str # PSE, NEQUI, DAVIPLATA, CARD, BANCOLOMBIA

class NequiPushPaymentSchema(BaseModel):
    orderId: str
    phoneNumber: str
    amountInCents: int

class DaviplataOTPPaymentSchema(BaseModel):
    orderId: str
    phoneNumber: str
    otpCode: str
    amountInCents: int

@router.post("/init")
async def initialize_payment(data: InitPaymentSchema, db: Session = Depends(get_db)):
    """
    Inicializa pago en Wompi mediante Stored Procedure `sp_payment_initiate`.
    """
    try:
        uuid.UUID(data.orderId)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID de pedido inválido")

    reference = f"REF-{uuid.uuid4().hex[:12].upper()}"
    signature = calculate_wompi_signature(reference, data.amountInCents, data.currency)

    res = call_sp(
        db,
        "SELECT sp_payment_initiate(:order_id, :method, :amount, :currency, :reference, :signature)",
        {
            "order_id": data.orderId,
            "method": data.paymentMethod,
            "amount": data.amountInCents,
            "currency": data.currency,
            "reference": reference,
            "signature": signature
        }
    )

    if not res or not res.get("success"):
        detail_msg = res.get("message", "Pedido no encontrado") if res else "Error iniciando pago."
        status_c = 400 if "inválido" in detail_msg else 404
        raise HTTPException(status_code=status_c, detail=detail_msg)

    return {
        "success": True,
        "reference": reference,
        "signature": signature,
        "publicKey": settings.WOMPI_PUBLIC_KEY,
        "currency": data.currency,
        "amountInCents": data.amountInCents
    }

@router.post("/nequi-push")
async def nequi_push_payment_endpoint(data: NequiPushPaymentSchema, db: Session = Depends(get_db)):
    """
    Inicia pago Push Nequi mediante Stored Procedure `sp_payment_create_nequi`.
    """
    try:
        uuid.UUID(data.orderId)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID de pedido inválido")

    reference = f"REF-NEQ-{uuid.uuid4().hex[:10].upper()}"
    signature = calculate_wompi_signature(reference, data.amountInCents)

    res_nequi = process_nequi_push_payment(data.phoneNumber, reference, data.amountInCents)

    res = call_sp(
        db,
        "SELECT sp_payment_create_nequi(:order_id, :amount, :reference, :tx_id, :signature)",
        {
            "order_id": data.orderId,
            "amount": data.amountInCents,
            "reference": reference,
            "tx_id": res_nequi.get("transactionId"),
            "signature": signature
        }
    )

    if not res or not res.get("success"):
        detail_msg = res.get("message", "Pedido no encontrado") if res else "Error registrando pago Nequi."
        status_c = 400 if "inválido" in detail_msg else 404
        raise HTTPException(status_code=status_c, detail=detail_msg)

    return {
        "success": True,
        "paymentId": res.get("paymentId"),
        "reference": reference,
        "nequiDetails": res_nequi
    }

@router.post("/daviplata-otp")
async def daviplata_otp_payment_endpoint(data: DaviplataOTPPaymentSchema, db: Session = Depends(get_db)):
    """
    Procesa cobro OTP Daviplata y actualiza orden a 'Facturado' mediante Stored Procedure `sp_payment_process_daviplata`.
    """
    try:
        uuid.UUID(data.orderId)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID de pedido inválido")

    reference = f"REF-DAV-{uuid.uuid4().hex[:10].upper()}"
    signature = calculate_wompi_signature(reference, data.amountInCents)

    res_davi = process_daviplata_otp_payment(data.phoneNumber, data.otpCode, reference, data.amountInCents)

    if res_davi.get("status") != "APPROVED":
        raise HTTPException(status_code=400, detail=res_davi.get("message", "Clave OTP Daviplata inválida"))

    res = call_sp(
        db,
        "SELECT sp_payment_process_daviplata(:order_id, :amount, :reference, :tx_id, :signature)",
        {
            "order_id": data.orderId,
            "amount": data.amountInCents,
            "reference": reference,
            "tx_id": res_davi.get("transactionId"),
            "signature": signature
        }
    )

    if not res or not res.get("success"):
        detail_msg = res.get("message", "Pedido no encontrado") if res else "Error registrando pago Daviplata."
        status_c = 400 if "inválido" in detail_msg else 404
        raise HTTPException(status_code=status_c, detail=detail_msg)

    return {
        "success": True,
        "paymentId": res.get("paymentId"),
        "reference": reference,
        "daviplataDetails": res_davi
    }

@router.post("/wompi-webhook")
async def wompi_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_signature: str = Header(None, alias="X-Signature")
):
    """
    Receptor asíncrono de eventos Wompi mediante Stored Procedure `sp_payment_process_wompi_webhook`.
    """
    payload = await request.json()

    if x_signature:
        is_valid = verify_wompi_webhook_signature(payload, x_signature)
        if not is_valid:
            raise HTTPException(status_code=401, detail="Firma criptográfica Wompi X-Signature inválida")

    event_data = payload.get("data", {}).get("transaction", {})
    reference = event_data.get("reference")
    status = event_data.get("status")

    if reference:
        call_sp(
            db,
            "SELECT sp_payment_process_wompi_webhook(:reference, :status, :tx_id, :raw_response::jsonb)",
            {
                "reference": reference,
                "status": status,
                "tx_id": event_data.get("id"),
                "raw_response": json.dumps(payload)
            }
        )

    return {"status": "event_processed"}
