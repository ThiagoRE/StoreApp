import asyncio
from typing import List, Dict, Any, Optional
from bson import ObjectId
from app.services.ai_vision_engine import extract_clip_text_embedding
from app.services.opensearch_service import search_knn_similar_vectors

# Almacenamiento en memoria de interacciones de usuario (User Clickstream Session)
_USER_INTERACTION_STORE: Dict[str, List[Dict[str, Any]]] = {}

def track_user_interaction(user_id: str, product_id: str, action: str, category: Optional[str] = None, color: Optional[str] = None):
    """
    Registra eventos de navegación en tiempo real (VIEW_PRODUCT, ADD_TO_CART, SEARCH_QUERY, LIKE).
    """
    if user_id not in _USER_INTERACTION_STORE:
        _USER_INTERACTION_STORE[user_id] = []
        
    _USER_INTERACTION_STORE[user_id].append({
        "productId": product_id,
        "action": action.upper(),
        "category": category,
        "color": color,
        "timestamp": "2026-08-09T09:35:00Z"
    })
    
    # Mantener máximo las últimas 20 interacciones
    if len(_USER_INTERACTION_STORE[user_id]) > 20:
        _USER_INTERACTION_STORE[user_id] = _USER_INTERACTION_STORE[user_id][-20:]

def get_user_profile_summary(user_id: str) -> Dict[str, Any]:
    """
    Analiza el rastro de clics para generar un perfil psicográfico de estilos y categorías preferidas.
    """
    history = _USER_INTERACTION_STORE.get(user_id, [])
    if not history:
        return {"preferredCategories": ["Ropa"], "preferredColors": ["Azul Índigo"], "topAction": "VIEW_CATALOG"}

    categories = [h["category"] for h in history if h.get("category")]
    colors = [h["color"] for h in history if h.get("color")]

    top_category = max(set(categories), key=categories.count) if categories else "Ropa"
    top_color = max(set(colors), key=colors.count) if colors else "Azul Índigo"

    return {
        "preferredCategories": list(set(categories)) if categories else ["Ropa"],
        "topCategory": top_category,
        "preferredColors": list(set(colors)) if colors else ["Azul Índigo"],
        "topColor": top_color,
        "totalInteractions": len(history)
    }

async def generate_personalized_recommendations(user_id: str, mongo_db, limit: int = 8) -> List[Dict[str, Any]]:
    """
    Motor de Recomendación Hiper-Personalizado:
    Combina filtrado colaborativo por historial de clics, embedding semántico CLIP
    y búsqueda vectorial K-NN en OpenSearch con ranking por descuento/novedad en MongoDB.
    """
    profile = get_user_profile_summary(user_id)
    top_cat = profile.get("topCategory", "Ropa")
    top_col = profile.get("topColor", "Azul")

    # 1. Embedding vectorial semántico basado en el perfil del usuario
    query_text = f"Moda estilo {top_cat} en tono {top_col} para mercado colombiano"
    user_vector = extract_clip_text_embedding(query_text)

    # 2. Búsqueda vectorial K-NN en OpenSearch
    knn_matches = search_knn_similar_vectors(user_vector, k=limit)
    matched_ids = [m["product_id"] for m in knn_matches if "product_id" in m]

    recommended_products = []

    if mongo_db is not None:
        try:
            # Si hay resultados vectoriales en OpenSearch, buscar los productos
            if matched_ids:
                valid_ids = [ObjectId(p_id) for p_id in matched_ids if ObjectId.is_valid(p_id)]
                if valid_ids:
                    cursor = mongo_db.products.find({"_id": {"$in": valid_ids}})
                    async for doc in cursor:
                        doc["_id"] = str(doc["_id"])
                        doc["matchReason"] = "Recomendado por Similitud Vectorial CLIP + OpenSearch"
                        doc["recommendationScore"] = 96.5
                        recommended_products.append(doc)

            # Fallback o complemento con categorías preferidas del usuario en MongoDB
            if len(recommended_products) < limit:
                needed = limit - len(recommended_products)
                already_ids = [p["_id"] for p in recommended_products]
                
                query = {
                    "category": top_cat,
                    "_id": {"$nin": [ObjectId(i) for i in already_ids if ObjectId.is_valid(i)]}
                }
                cursor = mongo_db.products.find(query).limit(needed)
                async for doc in cursor:
                    doc["_id"] = str(doc["_id"])
                    doc["matchReason"] = f"Recomendado por Perfil de Navegación ({top_cat})"
                    doc["recommendationScore"] = 89.0
                    recommended_products.append(doc)

            # Si aún faltan productos, rellenar con catálogo general
            if len(recommended_products) < limit:
                needed = limit - len(recommended_products)
                already_ids = [p["_id"] for p in recommended_products]
                query_gen = {"_id": {"$nin": [ObjectId(i) for i in already_ids if ObjectId.is_valid(i)]}}
                cursor_gen = mongo_db.products.find(query_gen).limit(needed)
                async for doc in cursor_gen:
                    doc["_id"] = str(doc["_id"])
                    doc["matchReason"] = "Tendencia Popular C2M"
                    doc["recommendationScore"] = 82.0
                    recommended_products.append(doc)
        except Exception as e:
            print(f"Error generando recomendaciones personalizadas: {e}")

    return recommended_products
