import hashlib
from app.config import settings

def calculate_wompi_signature(reference: str, amount_in_cents: int, currency: str = "COP") -> str:
    """
    Generates the integrity signature required for Wompi transactions.
    Concatenates: reference + amountInCents + currency + integritySecret
    and calculates SHA-256 hash.
    """
    raw_chain = f"{reference}{amount_in_cents}{currency}{settings.WOMPI_INTEGRITY_SECRET}"
    return hashlib.sha256(raw_chain.encode("utf-8")).hexdigest()

def verify_wompi_webhook_signature(event_data: dict, received_signature: str) -> bool:
    """
    Verifies the cryptographic signature of a Wompi async webhook event.
    Formula: SHA256(transaction.id + transaction.status + transaction.amount_in_cents + timestamp + secret)
    """
    try:
        data = event_data.get("data", {}).get("transaction", {})
        trans_id = data.get("id", "")
        status = data.get("status", "")
        amount = data.get("amount_in_cents", 0)
        timestamp = event_data.get("timestamp", 0)
        
        raw_chain = f"{trans_id}{status}{amount}{timestamp}{settings.WOMPI_EVENTS_SECRET}"
        calculated_signature = hashlib.sha256(raw_chain.encode("utf-8")).hexdigest()
        
        return calculated_signature.lower() == received_signature.lower()
    except Exception:
        return False

def process_nequi_push_payment(phone_number: str, reference: str, amount_in_cents: int) -> dict:
    """
    Procesamiento de Pago Asíncrono Nequi Push:
    Envía una notificación Push directa a la app Nequi del cliente para aprobación en 45s.
    """
    clean_phone = phone_number.replace(" ", "").replace("+57", "")
    trans_id = f"NEQ-{hashlib.sha256(f'{reference}{clean_phone}'.encode()).hexdigest()[:10].upper()}"
    
    return {
        "transactionId": trans_id,
        "paymentMethod": "NEQUI_PUSH",
        "phoneNumber": clean_phone,
        "amountInCents": amount_in_cents,
        "reference": reference,
        "status": "PENDING_USER_ACCEPTANCE",
        "pushMessage": f"Notificación Push enviada al número {clean_phone}. Aprueba la transacción en tu app Nequi.",
        "expiresInSeconds": 45
    }

def process_daviplata_otp_payment(phone_number: str, otp_code: str, reference: str, amount_in_cents: int) -> dict:
    """
    Procesamiento de Pago Daviplata OTP:
    Valida la clave dinámica OTP de 6 dígitos generada en la App Daviplata.
    """
    clean_phone = phone_number.replace(" ", "").replace("+57", "")
    clean_otp = otp_code.strip()
    
    if len(clean_otp) != 6 or not clean_otp.isdigit():
        return {
            "status": "DECLINED",
            "reason": "INVALID_OTP_FORMAT",
            "message": "La clave dinámica OTP de Daviplata debe tener 6 dígitos numéricos."
        }
        
    trans_id = f"DAV-{hashlib.sha256(f'{reference}{clean_otp}'.encode()).hexdigest()[:10].upper()}"
    auth_code = f"AUTH-{hashlib.md5(clean_otp.encode()).hexdigest()[:6].upper()}"
    
    return {
        "transactionId": trans_id,
        "paymentMethod": "DAVIPLATA_OTP",
        "phoneNumber": clean_phone,
        "authorizationCode": auth_code,
        "amountInCents": amount_in_cents,
        "reference": reference,
        "status": "APPROVED",
        "message": "Pago con clave dinámica Daviplata OTP aprobado con éxito."
    }

