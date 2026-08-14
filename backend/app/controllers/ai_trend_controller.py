from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db, call_sp
from app.services.ai_trend_service import analyze_social_media_trends, extract_fashion_attributes_clip
from app.services.ip_protection_service import inspect_ip_protection
from app.services.demand_forecast_service import forecast_demand_prophet_lstm, evaluate_automated_reorder_threshold

router = APIRouter(prefix="/ai", tags=["AI Trend Detection, IP Protection & Forecasting (PostgreSQL SP)"])

class AttributeExtractionSchema(BaseModel):
    description: str
    colorHexList: Optional[List[str]] = []

class IPInspectSchema(BaseModel):
    productName: str
    imageUrl: str

class AutoReorderSchema(BaseModel):
    skuId: str
    conversionRate: float
    ctrRate: float
    cartAddRate: float

@router.get("/social-trends")
async def get_social_media_trends():
    """Rastrea e indexa contenido viral en TikTok, Instagram y Pinterest."""
    return analyze_social_media_trends()

@router.post("/trigger-social-scrape")
async def trigger_social_scrape():
    """Ejecuta el crawler asíncrono en tiempo real para rastrear nuevas tendencias."""
    from app.services.social_crawler_service import scrape_colombian_fashion_trends
    trends = await scrape_colombian_fashion_trends()
    return {
        "status": "SUCCESS",
        "message": f"Escucha social ejecutada exitosamente. {len(trends)} tendencias procesadas.",
        "scrapedCount": len(trends),
        "topTrend": trends[0] if trends else None
    }

@router.post("/extract-attributes")
async def extract_attributes(data: AttributeExtractionSchema):
    """Inferencia por visión computacional / CLIP para extraer paletas de color y cortes."""
    return extract_fashion_attributes_clip(data.description, data.colorHexList or [])

@router.post("/ip-inspect")
async def inspect_ip(data: IPInspectSchema):
    """Microservicio de Inspección de Propiedad Intelectual contra marcas registradas."""
    return inspect_ip_protection(data.productName, data.imageUrl)

@router.get("/demand-forecast/{sku_id}")
async def get_demand_forecast(sku_id: str, db: Session = Depends(get_db)):
    """Previsión de demanda consultando serie histórica mediante Stored Procedure `sp_analytics_get_historical_sales`."""
    historical_sales = call_sp(db, "SELECT sp_analytics_get_historical_sales(:sku)", {"sku": sku_id})
    return forecast_demand_prophet_lstm(sku_id, historical_sales)

@router.post("/auto-reorder-check")
async def check_auto_reorder(data: AutoReorderSchema):
    """Evaluación continua de umbral crítico de reorden automático."""
    return evaluate_automated_reorder_threshold(
        sku_id=data.skuId,
        conversion_rate=data.conversionRate,
        ctr_rate=data.ctrRate,
        cart_add_rate=data.cartAddRate
    )
