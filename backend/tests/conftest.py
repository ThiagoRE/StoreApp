import os
import sys
import uuid
import json

# Ensure app package is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

import app.database
import app.models.sql_models  # Ensures all SQL table schemas are registered in Base.metadata for SQLite test DB

# Create in-memory SQLite engine for tests with StaticPool
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///file:testdb?mode=memory&cache=shared&uri=true"
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Monkeypatch database engine and SessionLocal for test suite
app.database.engine = test_engine
app.database.SessionLocal = TestingSessionLocal

from app.database import Base, get_db, get_mongo_db, call_sp
from app.main import app

# Hold connection open so shared in-memory SQLite database remains alive for the entire session
_anchor_connection = None

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Crea las tablas en la base de datos SQLite en memoria e inserta las tiendas de prueba mediante Stored Procedure."""
    global _anchor_connection
    _anchor_connection = test_engine.connect()
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()

    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "data")
    workshops_file = os.path.join(data_dir, "initial_workshops.json")

    if os.path.exists(workshops_file):
        with open(workshops_file, "r", encoding="utf-8") as f:
            sample_workshops = json.load(f)
        call_sp(db, "SELECT sp_seed_initial_workshops(:data::jsonb)", {"data": json.dumps(sample_workshops)})

    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Mock in-memory MongoDB product collection for testing
class MockMongoProductsCollection:
    def __init__(self):
        data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "data")
        products_file = os.path.join(data_dir, "initial_products.json")
        if os.path.exists(products_file):
            with open(products_file, "r", encoding="utf-8") as f:
                self.docs = json.load(f)
                for idx, doc in enumerate(self.docs):
                    doc["_id"] = f"mock_prod_id_{idx+1}"
        else:
            self.docs = []

    def find(self, query=None):
        docs = list(self.docs)
        if query:
            if "storeId" in query:
                s_query = str(query["storeId"]).lower()
                docs = [d for d in docs if s_query in d.get("storeId", "").lower()]
            if "category" in query:
                docs = [d for d in docs if d.get("category") == query["category"]]

        class MockCursor:
            def __init__(self, items):
                self.items = list(items)

            def sort(self, key, direction=1):
                if key == "discountedPrice":
                    self.items.sort(key=lambda x: x.get("discountedPrice", 0), reverse=(direction == -1))
                elif key == "created_at":
                    self.items.sort(key=lambda x: str(x.get("created_at", "")), reverse=(direction == -1))
                return self

            def limit(self, count):
                self.items = self.items[:count]
                return self

            def __aiter__(self):
                self._iter = iter(self.items)
                return self

            async def __anext__(self):
                try:
                    return next(self._iter)
                except StopIteration:
                    raise StopAsyncIteration

        return MockCursor(docs)

class MockGenericCollection:
    def __init__(self, initial_docs=None):
        self.docs = list(initial_docs) if initial_docs else []

    def _find_doc(self, query):
        for doc in self.docs:
            match = True
            for k, v in query.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                return doc
        return None

    async def find_one(self, query):
        doc = self._find_doc(query)
        return dict(doc) if doc is not None else None

    def find(self, query=None):
        matched = []
        if not query:
            matched = [dict(d) for d in self.docs]
        else:
            for doc in self.docs:
                match = True
                for k, v in query.items():
                    if doc.get(k) != v:
                        match = False
                        break
                if match:
                    matched.append(dict(doc))

        class MockCursor:
            def __init__(self, items):
                self.items = list(items)

            def sort(self, key, direction=1):
                return self

            def limit(self, count):
                self.items = self.items[:count]
                return self

            def __aiter__(self):
                self._iter = iter(self.items)
                return self

            async def __anext__(self):
                try:
                    return next(self._iter)
                except StopIteration:
                    raise StopAsyncIteration

        return MockCursor(matched)

    async def insert_one(self, doc):
        new_doc = dict(doc)
        if "_id" not in new_doc:
            new_doc["_id"] = f"mock_id_{uuid.uuid4().hex[:8]}"
        self.docs.append(new_doc)
        class InsertResult:
            inserted_id = new_doc["_id"]
        return InsertResult()

    async def find_one_and_update(self, query, update, upsert=False, return_document=True):
        doc = self._find_doc(query)
        if not doc and upsert:
            doc = dict(query)
            if "_id" not in doc:
                doc["_id"] = f"mock_id_{uuid.uuid4().hex[:8]}"
            self.docs.append(doc)

        if doc:
            if "$set" in update:
                for k, v in update["$set"].items():
                    doc[k] = v
            return dict(doc)
        return None

    async def update_one(self, query, update):
        doc = self._find_doc(query)
        if doc:
            if "$set" in update:
                for k, v in update["$set"].items():
                    doc[k] = v
        return None

    async def count_documents(self, query):
        return len(self.docs)

class MockMongoDB:
    def __init__(self):
        self.products = MockMongoProductsCollection()
        self.carts = MockGenericCollection()
        self.wishlists = MockGenericCollection()
        self.compare_lists = MockGenericCollection()
        self.reviews = MockGenericCollection()
        self.carousel_slides = MockGenericCollection()
        self.promotions = MockGenericCollection()
        self.site_config = MockGenericCollection()
        self.catalog_options = MockGenericCollection()

_mock_mongo_db_instance = MockMongoDB()

def override_get_mongo_db():
    return _mock_mongo_db_instance

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_mongo_db] = override_get_mongo_db

@pytest.fixture(scope="session")
def client():
    """FastAPI test client fixture."""
    with TestClient(app) as c:
        yield c
