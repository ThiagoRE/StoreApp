from typing import Dict, Any, List, Optional
import uuid
from sqlalchemy.orm import Session
from app.database import SessionLocal, call_sp
from app.services.carrier_client import CarrierAPIConnector

def calculate_logistics_routing(
    destination_city: str,
    weight_kg: float = 1.0,
    is_urgent: bool = False,
    db: Optional[Session] = None
) -> Dict[str, Any]:
    """
    Algoritmo de enrutamiento logístico inteligente:
    Consulta las tarifas dinámicas activas mediante Stored Procedure `sp_logistics_get_active_carrier_rates`
    y evalúa destino, peso y urgencia para seleccionar el operador óptimo.
    """
    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True

    try:
        carrier_records = call_sp(db, "SELECT sp_logistics_get_active_carrier_rates()")
        carriers_config = {}
        if carrier_records:
            for r in carrier_records:
                carriers_config[r["carrierName"]] = {
                    "type": r["carrierType"],
                    "baseFeeCOP": float(r["baseFeeCOP"]),
                    "pricePerKgCOP": float(r["pricePerKgCOP"]),
                    "estimatedDays": r["estimatedDays"],
                    "coverage": r["coverage"]
                }

        # Fallback de seguridad si no hay tarifas activas en la BD
        if not carriers_config:
            carriers_config = {
                "Coordinadora": {"type": "Nacional Masivo", "baseFeeCOP": 12000, "pricePerKgCOP": 2500, "estimatedDays": 3, "coverage": "Nacional"},
                "Servientrega": {"type": "Nacional + Logística Inversa", "baseFeeCOP": 13500, "pricePerKgCOP": 2800, "estimatedDays": 2, "coverage": "98% Territorio Nacional"}
            }

        city_lower = destination_city.lower().strip()
        is_main_city = any(c in city_lower for c in ["bogotá", "bogota", "medellín", "medellin", "cali", "barranquilla"])

        candidates = []
        for name, config in carriers_config.items():
            cost = config["baseFeeCOP"] + (weight_kg * config["pricePerKgCOP"])
            if is_urgent and is_main_city and name in ["99minutos", "Mensajeros Urbanos"]:
                cost *= 0.9
                score = 95.0
            elif not is_main_city and name in ["Servientrega", "Coordinadora"]:
                score = 90.0
            else:
                score = 80.0

            candidates.append({
                "carrier": name,
                "type": config["type"],
                "estimatedCostCOP": round(cost, 2),
                "estimatedDays": config["estimatedDays"],
                "coverage": config["coverage"],
                "score": score
            })

        candidates.sort(key=lambda x: (-x["score"], x["estimatedCostCOP"]))
        best_option = candidates[0] if candidates else {
            "carrier": "Servientrega", "type": "Nacional", "estimatedCostCOP": 13500.0, "estimatedDays": 2, "coverage": "Nacional", "score": 90.0
        }

        tracking_guia = CarrierAPIConnector.generate_official_tracking_guia(best_option["carrier"], "ORD-LOG-OPT")

        return {
            "optimalCarrier": best_option["carrier"],
            "recommendedCostCOP": best_option["estimatedCostCOP"],
            "estimatedDeliveryDays": best_option["estimatedDays"],
            "trackingNumber": tracking_guia["trackingNumber"],
            "guiaDetails": tracking_guia,
            "allCarrierQuotes": candidates
        }
    finally:
        if close_db:
            db.close()
