from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class SizeStockModel(BaseModel):
    id: str
    size: str
    stock: int

class ProductSpecifications(BaseModel):
    target: Optional[str] = "JUVENIL" # BABY, JUNIOR, JUVENIL, ADULTO
    measurements: Optional[Dict[str, str]] = Field(default_factory=dict)
    materiales: Optional[str] = None
    cuidado: Optional[str] = None

class ProductModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    storeId: str
    category: str # Ropa, Hogar, Cuidado Personal, Deportes, Tecnología
    type: str
    description: str
    colors: List[str] = Field(default_factory=list)
    price: float
    discount: float = 0.0
    discountedPrice: float
    cost: Optional[float] = None
    hechoEnColombia: bool = True
    importado: bool = False
    isNew: bool = False
    isOffer: bool = False
    sizes: List[SizeStockModel] = Field(default_factory=list)
    warehouse: str = "Bodega Venta" # Bodega Venta, Bodega Preventa, Bodega Outlet
    images: List[str] = Field(default_factory=list)
    specifications: Optional[ProductSpecifications] = Field(default_factory=ProductSpecifications)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "storeId": "taller-medellin-01",
                "category": "Ropa",
                "type": "Chaqueta Oversize C2M",
                "description": "Chaqueta de mezclilla 100% algodón colombiano",
                "colors": ["Azul Índigo", "Negro"],
                "price": 120000,
                "discount": 15,
                "discountedPrice": 102000,
                "hechoEnColombia": True,
                "isNew": True,
                "isOffer": True,
                "sizes": [{"id": "s1", "size": "M", "stock": 100}],
                "images": ["/cdn/uploads/chaqueta_medellin_1.webp"]
            }
        }

class CarouselSlideModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    title: str
    subtitle: str
    image: str
    tag: str
    link: Optional[str] = None
    order: int = 0
    active: bool = True

class PromotionModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    title: str
    description: str
    discountTag: str
    categoryTarget: str = "Hogar"
    buttonText: str = "Ver Ofertas"
    active: bool = True

class ReviewModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    productId: str
    customerName: str
    rating: int
    comment: str
    date: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SiteConfigModel(BaseModel):
    appName: str
    projectTitle: str
    supportEmail: str
    supportPhone: str
    location: str
    copyright: str

class CatalogOptionsModel(BaseModel):
    colorPalette: List[Dict[str, str]]
    measurementsList: List[Dict[str, str]]
    warehouses: List[Dict[str, str]]
    careTipsByCategory: Dict[str, str]

class CartItemModel(BaseModel):
    productId: str
    size: str
    quantity: int = 1

class CartModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    userId: str
    items: List[CartItemModel] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WishlistModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    userId: str
    productIds: List[str] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class CompareListModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    userId: str
    productIds: List[str] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


