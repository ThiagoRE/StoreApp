import random
import secrets
from typing import Dict, Any, List

COLOMBIAN_TREND_KEYWORDS = [
    {"keyword": "#OversizeMedellin", "platform": "TikTok", "viralScore": 98.4, "category": "Ropa", "volume24h": 45200},
    {"keyword": "#ModaUrbanaBogota", "platform": "Instagram", "viralScore": 94.1, "category": "Ropa", "volume24h": 32100},
    {"keyword": "#EstiloCaribe", "platform": "Pinterest", "viralScore": 89.6, "category": "Ropa", "volume24h": 18900},
    {"keyword": "#FeriaDeLasFloresOutfits", "platform": "TikTok", "viralScore": 96.8, "category": "Ropa", "volume24h": 51000},
]

def analyze_social_media_trends() -> List[Dict[str, Any]]:
    """
    Rastrea e indexa contenido viral (Social Listening) en TikTok, Instagram y Pinterest.
    Indexa contenido viral enfocado en la moda colombiana mediante el crawler asíncrono.
    """
    from app.services.social_crawler_service import get_cached_social_trends
    return get_cached_social_trends()


def extract_fashion_attributes_clip(description: str, color_hex_list: List[str]) -> Dict[str, Any]:
    """
    Simula la inferencia del modelo CLIP/Visión Convolucional para extraer paletas de color,
    tipos de corte y estampados de manera automatizada.
    """
    desc_lower = description.lower()
    
    cut_type = "Slim Fit"
    if "oversize" in desc_lower or "chaqueta" in desc_lower:
        cut_type = "Oversize / Holgado"
    elif "cargo" in desc_lower or "pantalon" in desc_lower:
        cut_type = "Relaxed Fit"

    texture = "Mezclilla Algodón" if "denim" in desc_lower or "chaqueta" in desc_lower else "Tejido Punto 100% Colombiano"
    
    return {
        "detectedCut": cut_type,
        "textureType": texture,
        "colorPalette": color_hex_list if color_hex_list else ["#000000", "#FFFFFF"],
        "climateSuitability": "Frío / Templado (Bogotá)" if "térmica" in desc_lower or "chaqueta" in desc_lower else "Cálido (Zonas Costeras / Cali)",
        "confidenceScore": 0.94
    }
