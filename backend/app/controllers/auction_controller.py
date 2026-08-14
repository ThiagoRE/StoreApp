import json
from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db, call_sp

router = APIRouter(prefix="/auctions", tags=["C2M Reverse Auctions & Vendor Bidding (PostgreSQL SP)"])

class BiddingQuoteSchema(BaseModel):
    workshopId: str
    unitPriceCOP: float
    productionLeadTimeDays: int
    minBatchUnits: int = 50
    maxBatchUnits: int = 500

class AuctionRankingResponseSchema(BaseModel):
    workshopId: str
    brandName: str
    unitPriceCOP: float
    productionLeadTimeDays: int
    qualityScore: float
    esgScore: float
    finalScore: float
    impressionSharePercent: float

def calculate_c2m_auction_score(
    unit_price: float,
    min_price: float,
    max_price: float,
    quality_score: float,
    lead_time_days: int,
    max_lead_time: int,
    esg_score: float
) -> float:
    """
    Calcula el puntaje ponderado de subasta inversa C2M:
    S = w1 * Price_Score + w2 * Quality_Score + w3 * LeadTime_Score + w4 * ESG_Score
    """
    w1 = settings.AUCTION_WEIGHT_PRICE
    w2 = settings.AUCTION_WEIGHT_QUALITY
    w3 = settings.AUCTION_WEIGHT_LEAD_TIME
    w4 = settings.AUCTION_WEIGHT_ESG

    if max_price > min_price:
        price_ratio = max(0.0, min(1.0, (max_price - unit_price) / (max_price - min_price)))
    else:
        price_ratio = 1.0

    quality_ratio = min(1.0, max(0.0, quality_score / 5.0))
    lead_ratio = max(0.0, min(1.0, (max_lead_time - lead_time_days) / max_lead_time)) if max_lead_time > 0 else 1.0
    esg_ratio = min(1.0, max(0.0, esg_score / 100.0))

    score = (w1 * price_ratio) + (w2 * quality_ratio) + (w3 * lead_ratio) + (w4 * esg_ratio)
    return round(score * 100.0, 2)

@router.post("/evaluate", response_model=List[AuctionRankingResponseSchema])
async def evaluate_reverse_auction(quotes: List[BiddingQuoteSchema], db: Session = Depends(get_db)):
    if not quotes:
        raise HTTPException(status_code=400, detail="Debe proporcionar al menos una cotización para licitar")

    prices = [q.unitPriceCOP for q in quotes]
    min_p, max_p = min(prices), max(prices)
    lead_times = [q.productionLeadTimeDays for q in quotes]
    max_lt = max(lead_times) if lead_times else 10
    if max_lt < 10:
        max_lt = 10

    # Consultar datos de talleres en lote usando Stored Procedure sp_auction_get_workshops_batch
    quotes_json = json.dumps([{"workshopId": q.workshopId} for q in quotes])
    db_workshops = call_sp(db, "SELECT sp_auction_get_workshops_batch(:quotes::jsonb)", {"quotes": quotes_json}) or []

    workshop_map = {}
    for w in db_workshops:
        workshop_map[w["id"]] = w

    results = []
    total_score = 0.0

    for q in quotes:
        w_data = workshop_map.get(q.workshopId, {})
        brand_name = w_data.get("brandName", "Taller Registrado")
        quality_score = float(w_data.get("qualityScore", 4.8))
        esg_score = float(w_data.get("esgScore", 95.0))

        final_score = calculate_c2m_auction_score(
            unit_price=q.unitPriceCOP,
            min_price=min_p,
            max_price=max_p,
            quality_score=quality_score,
            lead_time_days=q.productionLeadTimeDays,
            max_lead_time=max_lt,
            esg_score=esg_score
        )

        total_score += final_score
        results.append({
            "workshopId": q.workshopId,
            "brandName": brand_name,
            "unitPriceCOP": q.unitPriceCOP,
            "productionLeadTimeDays": q.productionLeadTimeDays,
            "qualityScore": quality_score,
            "esgScore": esg_score,
            "finalScore": final_score,
            "impressionSharePercent": 0.0
        })

    for item in results:
        share = (item["finalScore"] / total_score * 100.0) if total_score > 0 else (100.0 / len(results))
        item["impressionSharePercent"] = round(share, 1)

    results.sort(key=lambda x: x["finalScore"], reverse=True)

    # Transmitir evento en tiempo real por WebSocket a la sala de subastas
    try:
        from app.websocket_manager import ws_manager
        import asyncio
        asyncio.create_task(ws_manager.broadcast_global({
            "type": "AUCTION_RANKING_UPDATED",
            "data": results
        }))
    except Exception:
        pass

    return results
