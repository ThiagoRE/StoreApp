import io
from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from bson import ObjectId
from PIL import Image
from app.database import get_mongo_db
from app.models.mongo_models import ProductModel


router = APIRouter(prefix="/products", tags=["Products Catalog (MongoDB)"])

@router.get("/", response_model=List[ProductModel])
async def list_products(
    category: Optional[str] = None,
    store_id: Optional[str] = None,
    type: Optional[str] = None,
    warehouse: Optional[str] = None,
    hecho_en_colombia: Optional[bool] = None,
    importado: Optional[bool] = None,
    is_offer: Optional[bool] = None,
    is_new: Optional[bool] = None,
    q: Optional[str] = None,
    sort_by: Optional[str] = None,
    db = Depends(get_mongo_db)
):
    query = {}
    if category:
        query["category"] = category
    if store_id:
        query["storeId"] = store_id
    if type:
        query["type"] = type
    if warehouse:
        query["warehouse"] = warehouse
    if hecho_en_colombia is not None:
        query["hechoEnColombia"] = hecho_en_colombia
    if importado is not None:
        query["importado"] = importado
    if is_offer is not None:
        if is_offer:
            query["$or"] = [{"isOffer": True}, {"discount": {"$gt": 0}}]
        else:
            query["isOffer"] = False
    if is_new is not None:
        if is_new:
            query["$or"] = [{"isNew": True}, {"warehouse": "Bodega Preventa"}]
        else:
            query["isNew"] = False
    if q:
        q_lower = q.lower().strip()
        offer_keywords = ["oferta", "ofertas", "descuento", "descuentos", "rebaja", "rebajas", "promo", "promocion", "promociones", "sale", "off"]
        new_keywords = ["nuevo", "nuevos", "novedad", "novedades", "new", "estreno"]

        if any(k in q_lower for k in offer_keywords):
            q_filter = [{"isOffer": True}, {"discount": {"$gt": 0}}]
        elif any(k in q_lower for k in new_keywords):
            q_filter = [{"isNew": True}, {"warehouse": "Bodega Preventa"}]
        else:
            q_filter = [
                {"description": {"$regex": q, "$options": "i"}},
                {"type": {"$regex": q, "$options": "i"}},
                {"category": {"$regex": q, "$options": "i"}},
                {"storeId": {"$regex": q, "$options": "i"}}
            ]

        if "$or" in query:
            existing_or = query.pop("$or")
            query["$and"] = [{"$or": existing_or}, {"$or": q_filter}]
        else:
            query["$or"] = q_filter

    try:
        cursor = db.products.find(query)
        
        if sort_by == "price_asc":
            cursor = cursor.sort("discountedPrice", 1)
        elif sort_by == "price_desc":
            cursor = cursor.sort("discountedPrice", -1)
        elif sort_by == "date_desc":
            cursor = cursor.sort("created_at", -1)
        elif sort_by == "date_asc":
            cursor = cursor.sort("created_at", 1)

        products = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            products.append(doc)
        return products
    except Exception as err:
        print(f"Bypassing MongoDB live query (using fallback dataset): {err}")
        import os, json
        data_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "initial_products.json")
        if not os.path.exists(data_file):
            return []
        with open(data_file, "r", encoding="utf-8") as f:
            sample_docs = json.load(f)

        res = []
        for idx, doc in enumerate(sample_docs):
            doc["_id"] = f"fallback_prod_{idx+1}"
            if category and doc.get("category") != category:
                continue
            if store_id and store_id.lower() not in doc.get("storeId", "").lower():
                continue
            if type and doc.get("type") != type:
                continue
            res.append(doc)

        if sort_by == "price_asc":
            res.sort(key=lambda x: x.get("discountedPrice", 0))
        elif sort_by == "price_desc":
            res.sort(key=lambda x: x.get("discountedPrice", 0), reverse=True)
        elif sort_by == "date_desc":
            res.sort(key=lambda x: str(x.get("created_at", "")), reverse=True)

        return res

@router.get("/offers", response_model=List[ProductModel])
async def list_offer_products(category: Optional[str] = None, db = Depends(get_mongo_db)):
    query = {"$or": [{"isOffer": True}, {"discount": {"$gt": 0}}]}
    if category:
        query["category"] = category
    cursor = db.products.find(query)
    products = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        products.append(doc)
    return products

@router.get("/new-arrivals", response_model=List[ProductModel])
async def list_new_arrival_products(category: Optional[str] = None, db = Depends(get_mongo_db)):
    query = {"$or": [{"isNew": True}, {"warehouse": "Bodega Preventa"}]}
    if category:
        query["category"] = category
    cursor = db.products.find(query)
    products = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        products.append(doc)
    return products

class InteractionTrackSchema(BaseModel):
    userId: str
    productId: str
    action: str
    category: Optional[str] = None
    color: Optional[str] = None

@router.post("/track-interaction")
async def track_interaction(data: InteractionTrackSchema):
    """Registra eventos de navegación en tiempo real para el perfil psicográfico del usuario."""
    from app.services.recommendation_service import track_user_interaction
    track_user_interaction(
        user_id=data.userId,
        product_id=data.productId,
        action=data.action,
        category=data.category,
        color=data.color
    )
    return {"status": "SUCCESS", "message": "Interacción registrada correctamente para recomendaciones."}

@router.get("/recommendations/{user_id}", response_model=List[ProductModel])
async def get_personalized_recommendations_endpoint(
    user_id: str,
    limit: Optional[int] = 8,
    db = Depends(get_mongo_db)
):
    """
    Motor de Recomendaciones Hiper-Personalizado:
    Analiza la navegación de la sesión, clics y perfil psicográfico para sugerir catálogos dinámicos.
    """
    from app.services.recommendation_service import generate_personalized_recommendations
    return await generate_personalized_recommendations(user_id=user_id, mongo_db=db, limit=limit or 8)


@router.post("/visual-search", response_model=List[ProductModel])
async def visual_search_products(file: UploadFile = File(...), db = Depends(get_mongo_db)):
    """
    Inferencia por visión computacional (CLIP 512D Embeddings) y búsqueda vectorial K-NN en OpenSearch.
    Extrae la paleta cromática dominante y empareja productos semánticamente similares.
    """
    try:
        from app.services.ai_vision_engine import extract_clip_image_embedding, analyze_image_colors
        from app.services.opensearch_service import search_knn_similar_vectors

        contents = await file.read()
        
        # 1. Extracción de embedding vectorial de 512 dimensiones
        vector_512d = extract_clip_image_embedding(contents)
        color_info = analyze_image_colors(contents)
        dominant_tag = color_info.get("colorName", "Ropa").split()[0]

        # 2. Búsqueda vectorial K-NN en OpenSearch
        knn_results = search_knn_similar_vectors(vector_512d, k=8)
        matched_ids = [res["product_id"] for res in knn_results if "product_id" in res]

        products = []
        if matched_ids:
            # Buscar productos indexados en OpenSearch
            valid_ids = [ObjectId(p_id) for p_id in matched_ids if ObjectId.is_valid(p_id)]
            if valid_ids:
                cursor = db.products.find({"_id": {"$in": valid_ids}})
                async for doc in cursor:
                    doc["_id"] = str(doc["_id"])
                    products.append(doc)

        if not products:
            # Fallback semántico cromo-textual en catálogo MongoDB
            query = {"$or": [
                {"colors": {"$regex": dominant_tag, "$options": "i"}},
                {"description": {"$regex": dominant_tag, "$options": "i"}},
                {"type": {"$regex": dominant_tag, "$options": "i"}},
                {"category": "Ropa"}
            ]}
            cursor = db.products.find(query).limit(10)
            async for doc in cursor:
                doc["_id"] = str(doc["_id"])
                products.append(doc)

        if not products:
            cursor_all = db.products.find({}).limit(8)
            async for doc in cursor_all:
                doc["_id"] = str(doc["_id"])
                products.append(doc)

        return products
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error procesando la imagen de búsqueda visual: {str(e)}")

@router.get("/{product_id}", response_model=ProductModel)
async def get_product(product_id: str, db = Depends(get_mongo_db)):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="ID de producto inválido")
    
    doc = await db.products.find_one({"_id": ObjectId(product_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    doc["_id"] = str(doc["_id"])
    return doc

@router.post("/", response_model=ProductModel, status_code=201)
async def create_product(product: ProductModel, db = Depends(get_mongo_db)):
    product_dict = product.model_dump(by_alias=True, exclude={"id"})
    if product_dict.get("discount", 0) > 0:
        product_dict["isOffer"] = True
    result = await db.products.insert_one(product_dict)
    
    created = await db.products.find_one({"_id": result.inserted_id})
    created["_id"] = str(created["_id"])
    return created

@router.put("/{product_id}", response_model=ProductModel)
async def update_product(product_id: str, product: ProductModel, db = Depends(get_mongo_db)):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="ID de producto inválido")
    
    product_dict = product.model_dump(by_alias=True, exclude={"id"})
    if product_dict.get("discount", 0) > 0:
        product_dict["isOffer"] = True
    result = await db.products.update_one(
        {"_id": ObjectId(product_id)},
        {"$set": product_dict}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    updated = await db.products.find_one({"_id": ObjectId(product_id)})
    updated["_id"] = str(updated["_id"])
    return updated

@router.delete("/{product_id}")
async def delete_product(product_id: str, db = Depends(get_mongo_db)):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="ID de producto inválido")
    
    result = await db.products.delete_one({"_id": ObjectId(product_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    return {"message": "Producto eliminado exitosamente"}

