from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.logistics_service import calculate_logistics_routing

router = APIRouter(prefix="/logistics", tags=["Logistics & Last-Mile Routing (Colombia)"])

class RouteQuoteSchema(BaseModel):
    destinationCity: str
    weightKg: Optional[float] = 1.0
    isUrgent: Optional[bool] = False

class CO2FootprintSchema(BaseModel):
    originCity: str = "Medellín"
    destinationCity: str
    packageWeightKg: float = 1.0
    isGreenConsolidated: bool = True

@router.post("/route-quote")
async def get_route_quote(data: RouteQuoteSchema, db: Session = Depends(get_db)):
    if not data.destinationCity:
        raise HTTPException(status_code=400, detail="Debe especificar la ciudad de destino")
    return calculate_logistics_routing(
        destination_city=data.destinationCity,
        weight_kg=data.weightKg or 1.0,
        is_urgent=data.isUrgent or False,
        db=db
    )

@router.post("/carbon-footprint")
async def calculate_co2_footprint(data: CO2FootprintSchema):
    """
    Algoritmo del Módulo Ruta Verde:
    Calcula las emisiones estimadas de CO2 (en gramos) por trayecto.
    """
    # Factor de emisión aproximado: 120g CO2 / km por kg en transporte terrestre
    estimated_distance_km = 420.0 if "bogota" in data.destinationCity.lower() else 250.0
    base_emissions_g = estimated_distance_km * 0.12 * data.packageWeightKg
    
    if data.isGreenConsolidated:
        # Descuento del 35% de emisiones por consolidación de paquetes
        final_emissions_g = base_emissions_g * 0.65
        savings_g = base_emissions_g - final_emissions_g
    else:
        final_emissions_g = base_emissions_g
        savings_g = 0.0

    return {
        "originCity": data.originCity,
        "destinationCity": data.destinationCity,
        "estimatedDistanceKm": estimated_distance_km,
        "packageWeightKg": data.packageWeightKg,
        "isGreenConsolidated": data.isGreenConsolidated,
        "co2EmissionsGrams": round(final_emissions_g, 1),
        "co2SavingsGrams": round(savings_g, 1),
        "environmentalBadge": "Ruta Verde Consolidada 🌿" if data.isGreenConsolidated else "Envío Estándar"
    }

from fastapi.responses import Response
from app.services.pdf_label_service import generate_return_shipping_pdf

class ReturnLabelSchema(BaseModel):
    orderId: str
    carrier: str = "Servientrega"
    customerName: str = "Juan Pérez"
    customerAddress: str = "Calle 100 # 15-20, Bogotá D.C."
    workshopName: str = "Taller Confección Satélite Medellín"

@router.post("/return-label")
async def generate_return_label_pdf(data: ReturnLabelSchema):
    """
    Genera la etiqueta de devolución PDF para logística inversa con código de barras Code128.
    """
    pdf_bytes = generate_return_shipping_pdf(
        order_id=data.orderId,
        carrier=data.carrier,
        customer_name=data.customerName,
        customer_address=data.customerAddress,
        workshop_name=data.workshopName
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=guia_devolucion_{data.orderId}.pdf"}
    )

