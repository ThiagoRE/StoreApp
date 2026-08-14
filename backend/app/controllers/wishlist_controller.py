from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from app.database import get_mongo_db
from app.models.mongo_models import WishlistModel

router = APIRouter(prefix="/wishlist", tags=["Wishlist / Lista de Deseos (MongoDB)"])

class SyncWishlistSchema(BaseModel):
    productIds: List[str]

class ToggleWishlistSchema(BaseModel):
    productId: str

@router.get("/{user_id}", response_model=WishlistModel)
async def get_wishlist(user_id: str, db = Depends(get_mongo_db)):
    """
    Obtiene la lista de deseos del usuario o sesión desde MongoDB.
    """
    wishlist_doc = await db.wishlists.find_one({"userId": user_id})
    if not wishlist_doc:
        return WishlistModel(userId=user_id, productIds=[])
    
    wishlist_doc["_id"] = str(wishlist_doc["_id"])
    return wishlist_doc

@router.post("/{user_id}/toggle", response_model=WishlistModel)
async def toggle_wishlist_item(user_id: str, data: ToggleWishlistSchema, db = Depends(get_mongo_db)):
    """
    Alterna (agrega o quita) un producto de la lista de deseos en MongoDB.
    """
    now = datetime.now(timezone.utc)
    doc = await db.wishlists.find_one({"userId": user_id})
    
    product_ids = doc.get("productIds", []) if doc else []
    
    if data.productId in product_ids:
        product_ids.remove(data.productId)
    else:
        product_ids.append(data.productId)
        
    result = await db.wishlists.find_one_and_update(
        {"userId": user_id},
        {"$set": {"productIds": product_ids, "updated_at": now}},
        upsert=True,
        return_document=True
    )
    
    result["_id"] = str(result["_id"])
    return result

@router.put("/{user_id}", response_model=WishlistModel)
async def sync_wishlist(user_id: str, data: SyncWishlistSchema, db = Depends(get_mongo_db)):
    """
    Sincroniza y actualiza la lista de deseos completa en MongoDB.
    """
    now = datetime.now(timezone.utc)
    result = await db.wishlists.find_one_and_update(
        {"userId": user_id},
        {"$set": {"productIds": data.productIds, "updated_at": now}},
        upsert=True,
        return_document=True
    )
    result["_id"] = str(result["_id"])
    return result

@router.delete("/{user_id}", status_code=200)
async def clear_wishlist(user_id: str, db = Depends(get_mongo_db)):
    """
    Vacía la lista de deseos en MongoDB.
    """
    await db.wishlists.update_one(
        {"userId": user_id},
        {"$set": {"productIds": [], "updated_at": datetime.now(timezone.utc)}}
    )
    return {"success": True, "message": "Lista de deseos vaciada exitosamente."}
