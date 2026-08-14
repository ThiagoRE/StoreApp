import asyncio
import logging
from typing import Dict, Any
from app.database import mongo_db
from app.websocket_manager import ws_manager

logger = logging.getLogger("mongo_change_streams")

async def watch_collection_changes(collection_name: str, event_type: str):
    """
    Escucha eventos en tiempo real de una colección de MongoDB mediante Change Streams (collection.watch())
    y retransmite las notificaciones por WebSocket a todos los clientes conectados.
    """
    try:
        collection = mongo_db[collection_name]
        logger.info(f"Iniciando Change Stream listener para la colección '{collection_name}'...")
        async with collection.watch(full_document="updateLookup") as stream:
            async for change in stream:
                operation_type = change.get("operationType") # insert, update, replace, delete
                doc_id = str(change.get("documentKey", {}).get("_id", ""))
                full_doc = change.get("fullDocument")

                # Sanitizar ObjectId para JSON
                if full_doc and "_id" in full_doc:
                    full_doc["_id"] = str(full_doc["_id"])

                event_payload: Dict[str, Any] = {
                    "type": event_type,
                    "operation": operation_type,
                    "collection": collection_name,
                    "documentId": doc_id,
                    "data": full_doc,
                    "timestamp": change.get("clusterTime", None)
                }

                logger.info(f"Cambio detectado en MongoDB [{collection_name} -> {operation_type}]: ID {doc_id}")
                await ws_manager.broadcast_global(event_payload)
    except Exception as e:
        # Si MongoDB opera en modo Standalone (sin Replica Set), Change Streams arrojará error.
        # Capturamos el aviso suavemente para no interrumpir el arranque del backend.
        logger.warning(
            f"No se pudo iniciar Change Stream en '{collection_name}' "
            f"(requiere Replica Set en MongoDB o backend en entorno desacoplado): {e}"
        )

async def start_mongo_change_stream_listeners():
    """
    Inicia listeners asíncronos en segundo plano para las colecciones clave de MongoDB.
    """
    asyncio.create_task(watch_collection_changes("products", "PRODUCT_UPDATED"))
    asyncio.create_task(watch_collection_changes("promotions", "PROMOTION_UPDATED"))
    asyncio.create_task(watch_collection_changes("reviews", "REVIEW_ADDED"))
    asyncio.create_task(watch_collection_changes("carousel_slides", "CAROUSEL_UPDATED"))
