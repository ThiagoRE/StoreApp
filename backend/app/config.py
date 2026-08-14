import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "Startup E-Commerce C2M Colombia API"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # CORS Configuration
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:80,http://localhost:8000,http://localhost:3000")
    
    @property
    def CORS_ORIGINS_LIST(self) -> List[str]:
        if not self.CORS_ORIGINS or self.CORS_ORIGINS == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
    
    # PostgreSQL Configuration
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "c2m_user")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "c2m_pass123")
    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "postgres")
    POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "c2m_db")
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # MongoDB Configuration
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "c2m_catalog")
    
    # OpenSearch Configuration
    OPENSEARCH_HOST: str = os.getenv("OPENSEARCH_HOST", "opensearch")
    OPENSEARCH_PORT: int = int(os.getenv("OPENSEARCH_PORT", "9200"))
    
    # CDN & File Storage
    CDN_STORAGE_PATH: str = os.getenv(
        "CDN_STORAGE_PATH", 
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cdn_uploads")
    )
    CDN_BASE_URL: str = os.getenv("CDN_BASE_URL", "/cdn/uploads")
    
    # Wompi Configuration (Sandbox / Production)
    WOMPI_PUBLIC_KEY: str = os.getenv("WOMPI_PUBLIC_KEY", "pub_test_Q5y15g9yTFJmvA2gpFDr6Lupbmp4Uvox")
    WOMPI_INTEGRITY_SECRET: str = os.getenv("WOMPI_INTEGRITY_SECRET", "test_integrity_secret_key_12345")
    WOMPI_EVENTS_SECRET: str = os.getenv("WOMPI_EVENTS_SECRET", "test_events_secret_key_12345")
    
    # Logistics External Carrier API Endpoints & Secrets
    CARRIER_COORDINADORA_URL: str = os.getenv("CARRIER_COORDINADORA_URL", "https://sandbox.coordinadora.com/api/v1/quotes")
    CARRIER_SERVIENTREGA_URL: str = os.getenv("CARRIER_SERVIENTREGA_URL", "https://sandbox.servientrega.com/api/v1/shipment-rates")
    CARRIER_N99MINUTOS_URL: str = os.getenv("CARRIER_N99MINUTOS_URL", "https://sandbox.99minutos.com/api/v3/quotes")
    CARRIER_MENSAJEROSURBANOS_URL: str = os.getenv("CARRIER_MENSAJEROSURBANOS_URL", "https://sandbox.mensajerosurbanos.com/api/v1/services/quote")
    LOGISTICS_API_BEARER_TOKEN: str = os.getenv("LOGISTICS_API_BEARER_TOKEN", "Bearer C2M_COLOMBIA_LOGISTICS_SANDBOX_KEY_2026")

    # Social Listening & AI
    SOCIAL_LISTENING_SOURCE_URL: str = os.getenv("SOCIAL_LISTENING_SOURCE_URL", "https://trends.google.com/trends/trendingsearches/daily/rss?geo=CO")
    AUTO_REORDER_THRESHOLD_CRITICAL: float = float(os.getenv("AUTO_REORDER_THRESHOLD_CRITICAL", "0.045"))

    # C2M Reverse Auction Weights
    AUCTION_WEIGHT_PRICE: float = float(os.getenv("AUCTION_WEIGHT_PRICE", "0.40"))
    AUCTION_WEIGHT_QUALITY: float = float(os.getenv("AUCTION_WEIGHT_QUALITY", "0.25"))
    AUCTION_WEIGHT_LEAD_TIME: float = float(os.getenv("AUCTION_WEIGHT_LEAD_TIME", "0.20"))
    AUCTION_WEIGHT_ESG: float = float(os.getenv("AUCTION_WEIGHT_ESG", "0.15"))
    
    # Order & Logistics Defaults
    DEFAULT_CARRIER: str = os.getenv("DEFAULT_CARRIER", "Servientrega")
    DEFAULT_CITY: str = os.getenv("DEFAULT_CITY", "Bogotá D.C.")
    DEFAULT_WORKSHOP_CITY: str = os.getenv("DEFAULT_WORKSHOP_CITY", "Medellín")
    DEFAULT_WORKSHOP_DEPT: str = os.getenv("DEFAULT_WORKSHOP_DEPT", "Antioquia")
    DEFAULT_WORKSHOP_CAPACITY: int = int(os.getenv("DEFAULT_WORKSHOP_CAPACITY", "5000"))

    model_config = SettingsConfigDict(case_sensitive=True, extra="ignore")

settings = Settings()

settings = Settings()
