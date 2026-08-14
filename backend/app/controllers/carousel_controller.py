from typing import List
from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from app.database import get_mongo_db
from app.models.mongo_models import CarouselSlideModel

router = APIRouter(prefix="/carousel", tags=["Carousel Slides (MongoDB)"])

@router.get("/", response_model=List[CarouselSlideModel])
async def list_carousel_slides(db = Depends(get_mongo_db)):
    cursor = db.carousel_slides.find({"active": True}).sort("order", 1)
    slides = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        slides.append(doc)
    return slides

@router.post("/", response_model=CarouselSlideModel, status_code=201)
async def create_carousel_slide(slide: CarouselSlideModel, db = Depends(get_mongo_db)):
    slide_dict = slide.model_dump(by_alias=True, exclude={"id"})
    result = await db.carousel_slides.insert_one(slide_dict)
    created = await db.carousel_slides.find_one({"_id": result.inserted_id})
    created["_id"] = str(created["_id"])
    return created
