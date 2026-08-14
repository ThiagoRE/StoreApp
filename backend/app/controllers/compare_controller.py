from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.database import get_mongo_db
from app.models.mongo_models import CompareListModel

router = APIRouter(prefix="/compare", tags=["Product Comparison (MongoDB)"])

class SyncCompareSchema(BaseModel):
    productIds: List[str]

class ToggleCompareSchema(BaseModel):
    productId: str

@router.get("/{user_id}", response_model=CompareListModel)
async def get_compare_list(user_id: str, db = Depends(get_mongo_db)):
    """
    Obtiene la lista de comparación del usuario/sesión desde MongoDB.
    """
    doc = await db.compare_lists.find_one({"userId": user_id})
    if not doc:
        return CompareListModel(userId=user_id, productIds=[])
    
    doc["_id"] = str(doc["_id"])
    return doc

@router.post("/{user_id}/toggle", response_model=CompareListModel)
async def toggle_compare_item(user_id: str, data: ToggleCompareSchema, db = Depends(get_mongo_db)):
    """
    Alterna (agrega o quita) un producto de la lista de comparación en MongoDB.
    """
    now = datetime.now(timezone.utc)
    doc = await db.compare_lists.find_one({"userId": user_id})
    
    product_ids = doc.get("productIds", []) if doc else []
    
    if data.productId in product_ids:
        product_ids.remove(data.productId)
    else:
        product_ids.append(data.productId)
        
    result = await db.compare_lists.find_one_and_update(
        {"userId": user_id},
        {"$set": {"productIds": product_ids, "updated_at": now}},
        upsert=True,
        return_document=True
    )
    
    result["_id"] = str(result["_id"])
    return result

@router.post("/{user_id}", response_model=CompareListModel)
async def sync_compare_list(user_id: str, data: SyncCompareSchema, db = Depends(get_mongo_db)):
    """
    Sincroniza y actualiza la lista de comparación de productos en MongoDB.
    """
    now = datetime.now(timezone.utc)
    result = await db.compare_lists.find_one_and_update(
        {"userId": user_id},
        {"$set": {"productIds": data.productIds, "updated_at": now}},
        upsert=True,
        return_document=True
    )
    result["_id"] = str(result["_id"])
    return result

@router.delete("/{user_id}", status_code=200)
async def clear_compare_list(user_id: str, db = Depends(get_mongo_db)):
    """
    Vacía la lista de comparación en MongoDB.
    """
    await db.compare_lists.update_one(
        {"userId": user_id},
        {"$set": {"productIds": [], "updated_at": datetime.now(timezone.utc)}}
    )
    return {"success": True, "message": "Lista de comparación vaciada."}
