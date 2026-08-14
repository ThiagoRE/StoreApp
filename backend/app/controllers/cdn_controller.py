from fastapi import APIRouter, File, UploadFile, HTTPException
from app.services.cdn_service import process_and_save_image

router = APIRouter(prefix="/cdn", tags=["CDN Image Compression & Storage"])

@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    """
    Endpoint multipart para recibir una imagen, comprimirla a formato WebP,
    almacenarla en la CDN local y retornar su URL pública.
    """
    if not file:
        raise HTTPException(status_code=400, detail="Debe proporcionar un archivo de imagen")
    
    cdn_url = process_and_save_image(file)
    return {
        "success": True,
        "filename": file.filename,
        "cdn_url": cdn_url,
        "format": "webp"
    }
