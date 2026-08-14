import hashlib
from typing import Dict, Any, List

# Simulación de base de datos de patentes y marcas registradas en Colombia (SIC / Registro de Marcas)
REGISTERED_TRADEMARKS_DB = [
    {"trademarkName": "Marca Registrada Alfa", "signatureHash": "a1b2c3d4e5f6", "category": "Ropa"},
    {"trademarkName": "Diseño Industrial Beta Patente", "signatureHash": "f6e5d4c3b2a1", "category": "Calzado"},
]

def inspect_ip_protection(product_name: str, image_url: str) -> Dict[str, Any]:
    """
    Microservicio de Inspección de Propiedad Intelectual (IP Protection Engine).
    Analiza la similitud entre la nueva imagen y la base de datos de patentes registradas.
    Si la similitud supera el 85%, se bloquea la publicación automática.
    """
    raw_sig = hashlib.sha256(f"{product_name}{image_url}".encode('utf-8')).hexdigest()
    
    # Simular calculo de similitud vectorial de diseño
    similarity_percentage = 12.5 # Valor por defecto seguro

    if "copia" in product_name.lower() or "replica" in product_name.lower():
        similarity_percentage = 89.2
    elif "patente" in product_name.lower():
        similarity_percentage = 91.0

    is_blocked = similarity_percentage >= 85.0

    return {
        "productName": product_name,
        "signatureHash": raw_sig[:12],
        "similarityPercentage": round(similarity_percentage, 1),
        "thresholdLimit": 85.0,
        "status": "FLAGGED_FOR_LEGAL_REVIEW" if is_blocked else "APPROVED_FOR_PUBLICATION",
        "isBlocked": is_blocked,
        "matchedTrademark": "Marca Registrada Protegida SIC" if is_blocked else None,
        "message": "Publicación bloqueada por alta similitud con diseño registrado (IP Protection Engine)" if is_blocked else "Inspección de marcas aprobada con éxito."
    }
