from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from app.database import get_mongo_db
from app.models.mongo_models import CartModel, CartItemModel

router = APIRouter(prefix="/cart", tags=["Shopping Cart (MongoDB)"])

class SyncCartSchema(BaseModel):
    items: List[CartItemModel]

@router.get("/{user_id}", response_model=CartModel)
async def get_cart(user_id: str, db = Depends(get_mongo_db)):
    """
    Obtiene el carrito del cliente o sesión invitado desde MongoDB.
    """
    cart_doc = await db.carts.find_one({"userId": user_id})
    if not cart_doc:
        return CartModel(userId=user_id, items=[])
    
    cart_doc["_id"] = str(cart_doc["_id"])
    return cart_doc

@router.post("/{user_id}", response_model=CartModel)
async def sync_cart(user_id: str, data: SyncCartSchema, db = Depends(get_mongo_db)):
    """
    Guarda o reemplaza el carrito completo en MongoDB.
    """
    now = datetime.now(timezone.utc)
    items_dicts = [item.model_dump() for item in data.items]
    
    result = await db.carts.find_one_and_update(
        {"userId": user_id},
        {"$set": {"items": items_dicts, "updated_at": now}},
        upsert=True,
        return_document=True
    )
    
    result["_id"] = str(result["_id"])
    return result

@router.post("/{user_id}/item", response_model=CartModel)
async def add_item_to_cart(user_id: str, item: CartItemModel, db = Depends(get_mongo_db)):
    """
    Añade un ítem o incrementa su cantidad en el carrito en MongoDB.
    """
    now = datetime.now(timezone.utc)
    cart_doc = await db.carts.find_one({"userId": user_id})
    
    items = cart_doc.get("items", []) if cart_doc else []
    
    found = False
    for existing in items:
        if existing.get("productId") == item.productId and existing.get("size") == item.size:
            existing["quantity"] = existing.get("quantity", 1) + item.quantity
            found = True
            break
            
    if not found:
        items.append(item.model_dump())
        
    result = await db.carts.find_one_and_update(
        {"userId": user_id},
        {"$set": {"items": items, "updated_at": now}},
        upsert=True,
        return_document=True
    )
    result["_id"] = str(result["_id"])
    return result

@router.delete("/{user_id}", status_code=200)
async def clear_cart(user_id: str, db = Depends(get_mongo_db)):
    """
    Vacía el carrito en MongoDB.
    """
    await db.carts.update_one(
        {"userId": user_id},
        {"$set": {"items": [], "updated_at": datetime.now(timezone.utc)}}
    )
    return {"success": True, "message": "Carrito vaciado exitosamente."}
