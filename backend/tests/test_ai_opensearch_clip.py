import io
import pytest
from PIL import Image
from app.services.ai_vision_engine import (
    extract_clip_image_embedding,
    extract_clip_text_embedding,
    analyze_image_colors
)
from app.services.opensearch_service import (
    init_opensearch_knn_index,
    index_product_vector,
    search_knn_similar_vectors
)

def test_clip_image_embedding_generation():
    # Create sample image
    img = Image.new("RGB", (100, 100), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    image_bytes = buf.getvalue()

    vector_512d = extract_clip_image_embedding(image_bytes)
    assert isinstance(vector_512d, list)
    assert len(vector_512d) == 512
    # Verify vector normalization (L2 norm should equal ~1.0)
    l2_norm = sum(v * v for v in vector_512d)
    assert pytest.approx(l2_norm, 0.01) == 1.0

def test_clip_text_embedding_generation():
    text_vec = extract_clip_text_embedding("Chaqueta Oversize Medellin Denim")
    assert isinstance(text_vec, list)
    assert len(text_vec) == 512

def test_analyze_image_colors():
    img = Image.new("RGB", (50, 50), color=(220, 30, 30)) # Red
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    
    analysis = analyze_image_colors(buf.getvalue())
    assert analysis["colorName"] == "Rojo Carmesí"
    assert analysis["dominantHex"].startswith("#")

def test_opensearch_vector_indexing_and_knn_search():
    init_ok = init_opensearch_knn_index()
    # Ensure call executes safely
    assert isinstance(init_ok, bool)

    sample_vector = [0.01] * 512
    indexed = index_product_vector(
        product_id="test-prod-123",
        product_name="Chaqueta Test",
        category="Ropa",
        vector_512d=sample_vector
    )
    assert isinstance(indexed, bool)

    results = search_knn_similar_vectors(sample_vector, k=3)
    assert isinstance(results, list)

def test_visual_search_endpoint_with_image(client):
    img = Image.new("RGB", (64, 64), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)

    files = {"file": ("test_image.jpg", buf.getvalue(), "image/jpeg")}
    response = client.post("/api/v1/products/visual-search", files=files)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_track_interaction_endpoint(client):
    payload = {
        "userId": "USER-REC-101",
        "productId": "PROD-99",
        "action": "VIEW_PRODUCT",
        "category": "Ropa",
        "color": "Azul Índigo"
    }
    response = client.post("/api/v1/products/track-interaction", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"

def test_personalized_recommendations_endpoint(client):
    response = client.get("/api/v1/products/recommendations/USER-REC-101")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

