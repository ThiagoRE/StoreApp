import os
import json
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine, Base, mongo_db, SessionLocal, init_stored_procedures, call_sp
from app.websocket_manager import ws_manager
from app.mongo_change_streams import start_mongo_change_stream_listeners
from app.controllers import (
    cdn_controller, product_controller, order_controller, 
    workshop_controller, payment_controller, carousel_controller, 
    promotion_controller, review_controller, config_controller,
    auction_controller, logistics_controller, ai_trend_controller,
    bom_telemetry_controller, auth_controller, cart_controller,
    wishlist_controller, compare_controller
)

# Intentar crear tablas relacionales PostgreSQL al iniciar si no existen
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"PostgreSQL connection deferral/warning: {e}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API Middleware MVC para Plataforma E-Commerce C2M Colombia (PostgreSQL SP Engine)",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Garantizar que el directorio CDN exista y montarlo estáticamente
os.makedirs(settings.CDN_STORAGE_PATH, exist_ok=True)
app.mount("/cdn/uploads", StaticFiles(directory=settings.CDN_STORAGE_PATH), name="cdn_uploads")

# Incluir Rutas / Controladores
app.include_router(auth_controller.router, prefix=settings.API_V1_STR)
app.include_router(cdn_controller.router, prefix=settings.API_V1_STR)
app.include_router(product_controller.router, prefix=settings.API_V1_STR)
app.include_router(order_controller.router, prefix=settings.API_V1_STR)
app.include_router(workshop_controller.router, prefix=settings.API_V1_STR)
app.include_router(payment_controller.router, prefix=settings.API_V1_STR)
app.include_router(carousel_controller.router, prefix=settings.API_V1_STR)
app.include_router(promotion_controller.router, prefix=settings.API_V1_STR)
app.include_router(review_controller.router, prefix=settings.API_V1_STR)
app.include_router(config_controller.router, prefix=settings.API_V1_STR)
app.include_router(auction_controller.router, prefix=settings.API_V1_STR)
app.include_router(logistics_controller.router, prefix=settings.API_V1_STR)
app.include_router(ai_trend_controller.router, prefix=settings.API_V1_STR)
app.include_router(bom_telemetry_controller.router, prefix=settings.API_V1_STR)
app.include_router(cart_controller.router, prefix=settings.API_V1_STR)
app.include_router(wishlist_controller.router, prefix=settings.API_V1_STR)
app.include_router(compare_controller.router, prefix=settings.API_V1_STR)

@app.on_event("startup")
async def seed_initial_data():
    """Siembra datos iniciales en MongoDB y PostgreSQL mediante Stored Procedures desde archivos JSON."""
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    
    # Inicializar y compilar Stored Procedures PL/pgSQL en PostgreSQL
    try:
        init_stored_procedures()
    except Exception as e:
        print(f"Bypassing Stored Procedure compilation on startup: {e}")

    try:
        # Create MongoDB compound indexes for catalog performance
        await asyncio.wait_for(mongo_db.products.create_index([("storeId", 1), ("category", 1)]), timeout=1.5)
        await asyncio.wait_for(mongo_db.products.create_index([("isOffer", 1), ("discount", -1)]), timeout=1.5)
        await asyncio.wait_for(mongo_db.products.create_index([("warehouse", 1), ("isNew", -1)]), timeout=1.5)
        await asyncio.wait_for(mongo_db.products.create_index([("category", 1), ("price", 1)]), timeout=1.5)
        print("Índices compuestos de MongoDB inicializados correctamente.")
    except Exception as e:
        print(f"Bypassing MongoDB index creation (offline test mode / deferral): {e}")

    try:
        # Seed MongoDB Products Catalog
        count = await asyncio.wait_for(mongo_db.products.count_documents({}), timeout=1.5)
        products_file = os.path.join(data_dir, "initial_products.json")
        if os.path.exists(products_file):
            with open(products_file, "r", encoding="utf-8") as f:
                sample_products = json.load(f)
            imported_count = await mongo_db.products.count_documents({"importado": True})
            if count < len(sample_products) or imported_count < 2:
                await mongo_db.products.delete_many({})
                await mongo_db.products.insert_many(sample_products)
                print("MongoDB inicializado/actualizado con catálogo enriquecido de productos.")
    except Exception as e:
        print(f"Bypassing MongoDB products seed (offline test mode / deferral): {e}")

    try:
        # Seed MongoDB Carousel Slides
        count = await mongo_db.carousel_slides.count_documents({})
        if count == 0:
            carousel_file = os.path.join(data_dir, "initial_carousel.json")
            if os.path.exists(carousel_file):
                with open(carousel_file, "r", encoding="utf-8") as f:
                    sample_slides = json.load(f)
                await mongo_db.carousel_slides.insert_many(sample_slides)
                print("MongoDB inicializado con diapositivas del carrusel desde fuente de datos JSON.")
    except Exception as e:
        print(f"Error seeding MongoDB carousel: {e}")

    try:
        # Seed MongoDB Promotions
        count = await mongo_db.promotions.count_documents({})
        if count == 0:
            promotions_file = os.path.join(data_dir, "initial_promotions.json")
            if os.path.exists(promotions_file):
                with open(promotions_file, "r", encoding="utf-8") as f:
                    sample_promos = json.load(f)
                await mongo_db.promotions.insert_many(sample_promos)
                print("MongoDB inicializado con promociones desde fuente de datos JSON.")
    except Exception as e:
        print(f"Error seeding MongoDB promotions: {e}")

    try:
        # Seed MongoDB Reviews
        count = await mongo_db.reviews.count_documents({})
        if count == 0:
            reviews_file = os.path.join(data_dir, "initial_reviews.json")
            if os.path.exists(reviews_file):
                with open(reviews_file, "r", encoding="utf-8") as f:
                    sample_reviews = json.load(f)
                await mongo_db.reviews.insert_many(sample_reviews)
                print("MongoDB inicializado con reseñas desde fuente de datos JSON.")
    except Exception as e:
        print(f"Error seeding MongoDB reviews: {e}")

    try:
        # Seed MongoDB Site Config & Catalog Options
        count_cfg = await mongo_db.site_config.count_documents({})
        count_opt = await mongo_db.catalog_options.count_documents({})
        if count_cfg == 0 or count_opt == 0:
            config_file = os.path.join(data_dir, "initial_config.json")
            if os.path.exists(config_file):
                with open(config_file, "r", encoding="utf-8") as f:
                    cfg_data = json.load(f)
                if count_cfg == 0 and "siteConfig" in cfg_data:
                    doc = cfg_data["siteConfig"]
                    doc["type"] = "site_config"
                    await mongo_db.site_config.insert_one(doc)
                if count_opt == 0 and "catalogOptions" in cfg_data:
                    doc = cfg_data["catalogOptions"]
                    doc["type"] = "catalog_options"
                    await mongo_db.catalog_options.insert_one(doc)
                print("MongoDB inicializado con configuración y opciones del catálogo desde fuente de datos JSON.")
    except Exception as e:
        print(f"Error seeding MongoDB config: {e}")

    try:
        # Seed PostgreSQL Workshops & Carrier Rates via Stored Procedures
        db = SessionLocal()
        workshops_file = os.path.join(data_dir, "initial_workshops.json")
        if os.path.exists(workshops_file):
            with open(workshops_file, "r", encoding="utf-8") as f:
                sample_workshops = json.load(f)
            call_sp(db, "SELECT sp_seed_initial_workshops(:data::jsonb)", {"data": json.dumps(sample_workshops)})
            db.commit()
            print("PostgreSQL sincronizado mediante Stored Procedure con talleres confeccionistas y patrocinios.")

        initial_carriers = [
            {"carrier_name": "Coordinadora", "carrier_type": "Nacional Masivo", "base_fee_cop": 12000, "price_per_kg_cop": 2500, "estimated_days": 3, "coverage": "Nacional (1400 puntos)"},
            {"carrier_name": "Servientrega", "carrier_type": "Nacional + Logística Inversa", "base_fee_cop": 13500, "price_per_kg_cop": 2800, "estimated_days": 2, "coverage": "98% Territorio Nacional"},
            {"carrier_name": "99minutos", "carrier_type": "Urbano Exprés Same-Day / Next-Day", "base_fee_cop": 9500, "price_per_kg_cop": 1800, "estimated_days": 1, "coverage": "Bogotá, Medellín, Cali"},
            {"carrier_name": "Mensajeros Urbanos", "carrier_type": "Intra-urbano Corta Distancia", "base_fee_cop": 8000, "price_per_kg_cop": 1500, "estimated_days": 1, "coverage": "Ciudades Principales (Moto/Furgón)"}
        ]
        call_sp(db, "SELECT sp_seed_carrier_rates(:data::jsonb)", {"data": json.dumps(initial_carriers)})
        db.commit()
        print("PostgreSQL inicializado mediante Stored Procedure con tarifas logísticas de operadores.")
        
        db.close()
    except Exception as e:
        print(f"Error seeding PostgreSQL via SP: {e}")

    # Iniciar escuchadores en segundo plano para MongoDB Change Streams
    try:
        await start_mongo_change_stream_listeners()
    except Exception as e:
        print(f"Bypassing Mongo change stream init: {e}")

@app.websocket("/api/v1/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """Endpoint WebSocket central para reactividad y eventos en tiempo real."""
    await ws_manager.connect(websocket, client_id)
    try:
        while True:
            # Escuchar mensajes entrantes del cliente (suscripciones a salas o pings)
            data_str = await websocket.receive_text()
            try:
                msg = json.loads(data_str)
                action = msg.get("action")
                room = msg.get("room")
                if action == "subscribe" and room:
                    ws_manager.subscribe_to_room(client_id, room)
                    await ws_manager.send_personal_message(
                        {"type": "SUBSCRIBED", "room": room, "status": "SUCCESS"}, client_id
                    )
                elif action == "unsubscribe" and room:
                    ws_manager.unsubscribe_from_room(client_id, room)
                    await ws_manager.send_personal_message(
                        {"type": "UNSUBSCRIBED", "room": room, "status": "SUCCESS"}, client_id
                    )
                elif action == "ping":
                    await ws_manager.send_personal_message({"type": "PONG"}, client_id)
            except Exception:
                pass
    except WebSocketDisconnect:
        ws_manager.disconnect(client_id)
    except Exception:
        ws_manager.disconnect(client_id)

@app.get("/")
def root():
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "sp_engine": "PostgreSQL PL/pgSQL Stored Procedures Active",
        "realtime_ws": "/api/v1/ws/{client_id}",
        "docs": "/api/docs",
        "cdn_storage": settings.CDN_STORAGE_PATH
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "database_engine": "PostgreSQL Stored Procedures (PL/pgSQL)", "realtime": "WebSockets Active"}
