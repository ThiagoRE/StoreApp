from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from app.database import get_mongo_db
from app.models.mongo_models import PromotionModel

router = APIRouter(prefix="/promotions", tags=["Promotions & Offers (MongoDB)"])

@router.get("/active", response_model=PromotionModel)
async def get_active_promotion(db = Depends(get_mongo_db)):
    doc = await db.promotions.find_one({"active": True})
    if not doc:
        return {
            "title": "Ofertas de Temporada",
            "description": "Hasta 50% de descuento en artículos seleccionados de Hogar y Ropa.",
            "discountTag": "HASTA 50% OFF",
            "categoryTarget": "all",
            "buttonText": "Ver Ofertas",
            "active": True
        }
    doc["_id"] = str(doc["_id"])
    return doc

@router.get("/", response_model=List[PromotionModel])
async def list_promotions(db = Depends(get_mongo_db)):
    cursor = db.promotions.find({})
    promos = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        promos.append(doc)
    return promos

@router.post("/", response_model=PromotionModel, status_code=201)
async def create_promotion(promo: PromotionModel, db = Depends(get_mongo_db)):
    promo_dict = promo.model_dump(by_alias=True, exclude={"id"})
    result = await db.promotions.insert_one(promo_dict)
    created = await db.promotions.find_one({"_id": result.inserted_id})
    created["_id"] = str(created["_id"])
    return created

from pydantic import BaseModel
import secrets

class SpinWheelSchema(BaseModel):
    userId: str
    customerLtvCOP: float = 0.0

@router.post("/spin-wheel")
async def spin_reward_wheel(data: SpinWheelSchema, db = Depends(get_mongo_db)):
    """
    Ruleta de Premios de Gamificación Social:
    Determina la recompensa según el LTV (Lifetime Value) del cliente y entrega cupones únicos.
    """
    is_vip = data.customerLtvCOP >= 500000.0

    prizes_vip = [
        {"title": "30% OFF VIP C2M", "code": f"VIP-30-{secrets.token_hex(3).upper()}", "type": "DISCOUNT", "val": 30},
        {"title": "Bono $50,000 COP Cash", "code": f"CASH-50K-{secrets.token_hex(3).upper()}", "type": "CASH", "val": 50000},
        {"title": "Envío Exprés Gratis", "code": f"FREESHIP-{secrets.token_hex(3).upper()}", "type": "SHIPPING", "val": 0},
    ]

    prizes_standard = [
        {"title": "15% OFF en Chaquetas", "code": f"C2M-15-{secrets.token_hex(3).upper()}", "type": "DISCOUNT", "val": 15},
        {"title": "20% OFF Moda Urbana", "code": f"C2M-20-{secrets.token_hex(3).upper()}", "type": "DISCOUNT", "val": 20},
        {"title": "Envío Estándar Gratis", "code": f"SHIP-FREE-{secrets.token_hex(3).upper()}", "type": "SHIPPING", "val": 0},
    ]

    selected_pool = prizes_vip if is_vip else prizes_standard
    chosen_prize = secrets.choice(selected_pool)

    reward_doc = {
        "userId": data.userId,
        "title": chosen_prize["title"],
        "couponCode": chosen_prize["code"],
        "type": chosen_prize["type"],
        "discountValue": chosen_prize["val"],
        "isVipTier": is_vip,
        "claimed": False,
        "createdAt": "2026-08-08T12:15:00Z"
    }

    if db is not None:
        try:
            await db.user_rewards.insert_one(reward_doc)
            if "_id" in reward_doc:
                reward_doc["_id"] = str(reward_doc["_id"])
        except Exception:
            pass

    return {
        "success": True,
        "reward": reward_doc,
        "isVipTier": is_vip,
        "message": f"¡Felicidades! Has ganado {chosen_prize['title']} por tu nivel LTV."
    }

@router.get("/my-rewards/{user_id}")
async def list_user_rewards(user_id: str, db = Depends(get_mongo_db)):
    """
    Lista los cupones y premios ganados por un usuario mediante gamificación.
    """
    rewards = []
    if db is not None:
        try:
            cursor = db.user_rewards.find({"userId": user_id})
            async for doc in cursor:
                doc["_id"] = str(doc["_id"])
                rewards.append(doc)
        except Exception:
            pass
    return rewards

