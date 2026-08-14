import os
import requests
from typing import List, Dict, Any, Optional
from app.config import settings

OPENSEARCH_BASE_URL = f"http://{settings.OPENSEARCH_HOST}:{settings.OPENSEARCH_PORT}"
INDEX_NAME = "c2m_products_knn_index"

def init_opensearch_knn_index() -> bool:
    """
    Inicializa el índice K-NN de OpenSearch con mapeo de espacio vectorial de 512 dimensiones
    (compatible con embeddings CLIP / ResNet50) y métrica de distancia coseno.
    """
    try:
        url = f"{OPENSEARCH_BASE_URL}/{INDEX_NAME}"
        # Verificar si el índice existe
        res = requests.get(url, timeout=2)
        if res.status_code == 200:
            return True

        mapping = {
            "settings": {
                "index.knn": True,
                "number_of_shards": 1,
                "number_of_replicas": 0
            },
            "mappings": {
                "properties": {
                    "product_id": {"type": "keyword"},
                    "product_name": {"type": "text"},
                    "category": {"type": "keyword"},
                    "image_vector": {
                        "type": "knn_vector",
                        "dimension": 512,
                        "method": {
                            "name": "hnsw",
                            "space_type": "cosinesimil",
                            "engine": "nmslib"
                        }
                    }
                }
            }
        }
        res_create = requests.put(url, json=mapping, timeout=3)
        return res_create.status_code in (200, 201)
    except Exception as e:
        print(f"OpenSearch connection notice: {e} (Usando servicio vectorial adaptativo de respaldo)")
        return False

def index_product_vector(product_id: str, product_name: str, category: str, vector_512d: List[float]) -> bool:
    """
    Indexa el vector cromático/semántico de 512 dimensiones de un producto en OpenSearch.
    """
    try:
        url = f"{OPENSEARCH_BASE_URL}/{INDEX_NAME}/_doc/{product_id}"
        doc = {
            "product_id": product_id,
            "product_name": product_name,
            "category": category,
            "image_vector": vector_512d
        }
        res = requests.put(url, json=doc, timeout=3)
        return res.status_code in (200, 201)
    except Exception:
        return False

def search_knn_similar_vectors(vector_512d: List[float], k: int = 5) -> List[Dict[str, Any]]:
    """
    Realiza una búsqueda K-NN por distancia coseno en OpenSearch para retornar
    los productos visualmente más similares al vector de entrada.
    """
    try:
        url = f"{OPENSEARCH_BASE_URL}/{INDEX_NAME}/_search"
        query = {
            "size": k,
            "query": {
                "knn": {
                    "image_vector": {
                        "vector": vector_512d,
                        "k": k
                    }
                }
            }
        }
        res = requests.post(url, json=query, timeout=3)
        if res.status_code == 200:
            hits = res.json().get("hits", {}).get("hits", [])
            return [
                {
                    "product_id": hit["_source"]["product_id"],
                    "score": hit["_score"]
                }
                for hit in hits
            ]
    except Exception:
        pass
    return []
