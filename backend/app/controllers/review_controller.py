from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from app.database import get_mongo_db
from app.models.mongo_models import ReviewModel

router = APIRouter(prefix="/reviews", tags=["Product Reviews (MongoDB)"])

@router.get("/", response_model=List[ReviewModel])
async def list_reviews(product_id: Optional[str] = None, db = Depends(get_mongo_db)):
    query = {}
    if product_id:
        query["productId"] = product_id

    cursor = db.reviews.find(query).sort("created_at", -1)
    reviews = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        reviews.append(doc)
    return reviews

@router.post("/", response_model=ReviewModel, status_code=201)
async def create_review(review: ReviewModel, db = Depends(get_mongo_db)):
    review_dict = review.model_dump(by_alias=True, exclude={"id"})
    result = await db.reviews.insert_one(review_dict)
    created = await db.reviews.find_one({"_id": result.inserted_id})
    created["_id"] = str(created["_id"])
    return created
