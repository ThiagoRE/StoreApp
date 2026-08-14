import os
import uuid
from io import BytesIO
from PIL import Image
from fastapi import UploadFile, HTTPException
from app.config import settings

def process_and_save_image(file: UploadFile, max_dimension: int = 1200, quality: int = 80) -> str:
    """
    Receives an uploaded image file, compresses it into WebP format,
    resizes it if it exceeds max_dimension, saves it in CDN storage,
    and returns its CDN public URL.
    """
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Formato de archivo no soportado. Formatos permitidos: {', '.join(allowed_extensions)}"
        )
    
    try:
        contents = file.file.read()
        image = Image.open(BytesIO(contents))
        
        # Convert RGBA/P to RGB if converting to WebP (WebP supports RGBA, but RGB ensures uniform compression)
        if image.mode in ("RGBA", "P"):
            background = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "RGBA":
                background.paste(image, mask=image.split()[3])
            else:
                background.paste(image)
            image = background
        elif image.mode != "RGB":
            image = image.convert("RGB")
        
        # Resize if dimensions exceed max_dimension
        width, height = image.size
        if width > max_dimension or height > max_dimension:
            if width > height:
                new_width = max_dimension
                new_height = int(height * (max_dimension / width))
            else:
                new_height = max_dimension
                new_width = int(width * (max_dimension / height))
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Ensure CDN directory exists
        os.makedirs(settings.CDN_STORAGE_PATH, exist_ok=True)
        
        # Generate unique filename
        filename = f"{uuid.uuid4().hex}.webp"
        filepath = os.path.join(settings.CDN_STORAGE_PATH, filename)
        
        # Save compressed WebP image
        image.save(filepath, "WEBP", quality=quality, optimize=True)
        
        # Return public CDN URL
        return f"{settings.CDN_BASE_URL}/{filename}"

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error procesando la imagen: {str(e)}")
