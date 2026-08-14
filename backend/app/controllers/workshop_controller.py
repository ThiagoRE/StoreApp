import hashlib
from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db, call_sp

router = APIRouter(prefix="/workshops", tags=["Workshops / Talleres C2M (PostgreSQL SP)"])

class CreateWorkshopSchema(BaseModel):
    nit: str
    razonSocial: str
    brandName: str
    brandLogo: Optional[str] = None
    slogan: Optional[str] = None
    direccion: str
    telefono: str
    email: str
    password: Optional[str] = None
    city: Optional[str] = settings.DEFAULT_WORKSHOP_CITY
    department: Optional[str] = settings.DEFAULT_WORKSHOP_DEPT
    installedCapacityUnits: Optional[int] = settings.DEFAULT_WORKSHOP_CAPACITY
    isSponsored: Optional[bool] = False
    sponsorPriority: Optional[int] = 0
    sponsorTier: Optional[str] = "FREE"

class UpdateSponsorshipSchema(BaseModel):
    isSponsored: bool
    sponsorPriority: int
    sponsorTier: str

class UpdateWorkshopProfileSchema(BaseModel):
    nit: Optional[str] = None
    razonSocial: Optional[str] = None
    brandName: Optional[str] = None
    brandLogo: Optional[str] = None
    slogan: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    department: Optional[str] = None
    installedCapacityUnits: Optional[int] = None
    categories: Optional[List[str]] = None

@router.post("/", status_code=201)
async def create_workshop(data: CreateWorkshopSchema, db: Session = Depends(get_db)):
    """Creación de taller mediante Stored Procedure `sp_workshop_create`."""
    pass_hash = hashlib.sha256(data.password.encode("utf-8")).hexdigest() if data.password else None

    res = call_sp(
        db,
        """SELECT sp_workshop_create(
            :nit, :razon_social, :brand_name, :brand_logo, :slogan,
            :direccion, :telefono, :email, :password_hash, :city,
            :department, :installed_capacity, :is_sponsored, :sponsor_priority, :sponsor_tier
        )""",
        {
            "nit": data.nit,
            "razon_social": data.razonSocial,
            "brand_name": data.brandName,
            "brand_logo": data.brandLogo,
            "slogan": data.slogan,
            "direccion": data.direccion,
            "telefono": data.telefono,
            "email": data.email,
            "password_hash": pass_hash,
            "city": data.city or settings.DEFAULT_WORKSHOP_CITY,
            "department": data.department or settings.DEFAULT_WORKSHOP_DEPT,
            "installed_capacity": data.installedCapacityUnits or settings.DEFAULT_WORKSHOP_CAPACITY,
            "is_sponsored": data.isSponsored or False,
            "sponsor_priority": data.sponsorPriority or 0,
            "sponsor_tier": data.sponsorTier or "FREE"
        }
    )

    if not res or not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message", "El taller con este NIT o correo ya se encuentra registrado") if res else "Error en registro de taller.")

    return res

@router.get("/sponsored")
async def list_sponsored_workshops(db: Session = Depends(get_db)):
    """Retorna tiendas con patrocinio activo mediante Stored Procedure `sp_workshop_list_sponsored`."""
    res = call_sp(db, "SELECT sp_workshop_list_sponsored()")
    return res or []

@router.get("/")
async def list_workshops(db: Session = Depends(get_db)):
    """Listado completo de talleres mediante Stored Procedure `sp_workshop_list_all`."""
    res = call_sp(db, "SELECT sp_workshop_list_all()")
    return res or []

@router.get("/{workshop_id}")
async def get_workshop(workshop_id: str, db: Session = Depends(get_db)):
    """Obtiene detalle de taller mediante Stored Procedure `sp_workshop_get_by_id_or_nit_or_brand`."""
    res = call_sp(db, "SELECT sp_workshop_get_by_id_or_nit_or_brand(:search)", {"search": workshop_id})
    if not res or not res.get("success"):
        raise HTTPException(status_code=404, detail="Tienda no encontrada")
    return res["store"]

@router.put("/{workshop_id}/sponsor")
async def update_workshop_sponsor(workshop_id: str, data: UpdateSponsorshipSchema, db: Session = Depends(get_db)):
    """Actualiza patrocinio mediante Stored Procedure `sp_workshop_update_sponsor`."""
    res = call_sp(
        db,
        "SELECT sp_workshop_update_sponsor(:id, :is_sponsored, :priority, :tier)",
        {
            "id": workshop_id,
            "is_sponsored": data.isSponsored,
            "priority": data.sponsorPriority,
            "tier": data.sponsorTier
        }
    )
    if not res or not res.get("success"):
        raise HTTPException(status_code=404, detail="Tienda no encontrada")
    return res

@router.put("/{workshop_id}")
async def update_workshop_profile(workshop_id: str, data: UpdateWorkshopProfileSchema, db: Session = Depends(get_db)):
    """Actualiza perfil de taller mediante Stored Procedure `sp_workshop_update_profile`."""
    res = call_sp(
        db,
        """SELECT sp_workshop_update_profile(
            :id, :nit, :razon_social, :brand_name, :brand_logo, :slogan,
            :direccion, :telefono, :email, :city, :department, :installed_capacity
        )""",
        {
            "id": workshop_id,
            "nit": data.nit,
            "razon_social": data.razonSocial,
            "brand_name": data.brandName,
            "brand_logo": data.brandLogo,
            "slogan": data.slogan,
            "direccion": data.direccion,
            "telefono": data.telefono,
            "email": data.email,
            "city": data.city,
            "department": data.department,
            "installed_capacity": data.installedCapacityUnits
        }
    )
    if not res or not res.get("success"):
        detail_msg = res.get("message", "Tienda o taller no encontrado") if res else "Tienda o taller no encontrado"
        status_c = 400 if "pertenece" in detail_msg else 404
        raise HTTPException(status_code=status_c, detail=detail_msg)
    return res

class WorkshopLoginSchema(BaseModel):
    nitOrEmail: str
    password: Optional[str] = None

@router.post("/login")
async def login_workshop(data: WorkshopLoginSchema, db: Session = Depends(get_db)):
    """Autenticación de taller mediante Stored Procedure `sp_workshop_login`."""
    res = call_sp(db, "SELECT sp_workshop_login(:identifier)", {"identifier": data.nitOrEmail})
    if not res or not res.get("success"):
        raise HTTPException(status_code=401, detail="Tienda o taller no encontrado con los datos ingresados")

    pwd_hash = res.get("passwordHash")
    if pwd_hash:
        if not data.password:
            raise HTTPException(status_code=401, detail="Se requiere la contraseña para iniciar sesión.")
        input_hash = hashlib.sha256(data.password.encode("utf-8")).hexdigest()
        if input_hash != pwd_hash:
            raise HTTPException(status_code=401, detail="Contraseña incorrecta para la tienda o taller.")

    return {
        "success": True,
        "message": "Autenticación de tienda exitosa.",
        "token": res.get("token"),
        "expiresIn": 86400,
        "store": res.get("store")
    }
