import os
import json
from fastapi import APIRouter, Depends
from app.database import get_mongo_db

router = APIRouter(prefix="/config", tags=["Site Config & Catalog Options (MongoDB)"])

def get_initial_config_file_data() -> dict:
    data_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "initial_config.json")
    if os.path.exists(data_file):
        try:
            with open(data_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

@router.get("/site")
async def get_site_config(db = Depends(get_mongo_db)):
    doc = await db.site_config.find_one({"type": "site_config"})
    if doc:
        doc.pop("_id", None)
        doc.pop("type", None)
        return doc
    
    file_data = get_initial_config_file_data()
    return file_data.get("siteConfig", {})

@router.get("/catalog-options")
async def get_catalog_options(db = Depends(get_mongo_db)):
    doc = await db.catalog_options.find_one({"type": "catalog_options"})
    if doc:
        doc.pop("_id", None)
        doc.pop("type", None)
        return doc
        
    file_data = get_initial_config_file_data()
    return file_data.get("catalogOptions", {})
