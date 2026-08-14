import json
import hashlib
from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db, call_sp

router = APIRouter(prefix="/auth", tags=["User Authentication & Customer Profile (PostgreSQL SP)"])

class AddressSchema(BaseModel):
    id: Optional[str] = None
    label: str
    address: str
    isDefaultShipping: Optional[bool] = False

class RegisterUserSchema(BaseModel):
    name: str
    email: str
    password: str
    docType: Optional[str] = "CC"
    docNumber: str
    phone: str
    addresses: Optional[List[AddressSchema]] = []
    habeasDataAccepted: Optional[bool] = True

class LoginSchema(BaseModel):
    email: str
    password: str

class UpdateProfileSchema(BaseModel):
    name: Optional[str] = None
    docType: Optional[str] = None
    docNumber: Optional[str] = None
    phone: Optional[str] = None
    addresses: Optional[List[AddressSchema]] = None

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

@router.post("/register", status_code=201)
async def register_user(data: RegisterUserSchema, db: Session = Depends(get_db)):
    """
    Registro de nuevo usuario/cliente en PostgreSQL mediante Stored Procedure `sp_user_register`.
    """
    pass_hash = hash_password(data.password)
    addr_json = json.dumps([a.model_dump() for a in data.addresses]) if data.addresses else "[]"

    res = call_sp(
        db,
        "SELECT sp_user_register(:email, :password_hash, :full_name, :doc_type, :doc_number, :phone, :addresses::jsonb, :habeas_accepted)",
        {
            "email": data.email,
            "password_hash": pass_hash,
            "full_name": data.name,
            "doc_type": data.docType or "CC",
            "doc_number": data.docNumber,
            "phone": data.phone,
            "addresses": addr_json,
            "habeas_accepted": data.habeasDataAccepted if data.habeasDataAccepted is not None else True
        }
    )

    if not res or not res.get("success"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=res.get("message", "Error al registrar usuario.") if res else "Error registrando usuario."
        )

    return res

@router.post("/login")
async def login_user(data: LoginSchema, db: Session = Depends(get_db)):
    """
    Autenticación de cliente en PostgreSQL mediante Stored Procedure `sp_user_get_by_email`.
    """
    res = call_sp(
        db,
        "SELECT sp_user_get_by_email(:email)",
        {"email": data.email}
    )

    if not res or not res.get("success"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas. Usuario no registrado."
        )

    pass_hash = hash_password(data.password)
    if res.get("passwordHash") != pass_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Contraseña incorrecta."
        )

    user_dict = {
        "id": res["id"],
        "name": res["name"],
        "email": res["email"],
        "docType": res["docType"],
        "docNumber": res["docNumber"],
        "phone": res["phone"],
        "role": res["role"],
        "addresses": res.get("addresses") or [],
        "habeasDataAccepted": res.get("habeasDataAccepted", True),
        "createdAt": res.get("createdAt")
    }

    token = f"C2M-TOKEN-{res['id'].replace('-', '')[:12].upper()}"
    return {
        "success": True,
        "message": "Autenticación exitosa.",
        "user": user_dict,
        "token": token
    }

@router.get("/me/{email}")
async def get_current_user_profile(email: str, db: Session = Depends(get_db)):
    """
    Obtiene el perfil completo del usuario mediante Stored Procedure `sp_user_get_profile`.
    """
    res = call_sp(
        db,
        "SELECT sp_user_get_profile(:email)",
        {"email": email}
    )

    if not res or not res.get("success"):
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return {
        "id": res["id"],
        "name": res["name"],
        "email": res["email"],
        "docType": res["docType"],
        "docNumber": res["docNumber"],
        "phone": res["phone"],
        "role": res["role"],
        "addresses": res.get("addresses") or [],
        "habeasDataAccepted": res.get("habeasDataAccepted", True),
        "createdAt": res.get("createdAt")
    }

@router.put("/profile/{email}")
async def update_user_profile(email: str, data: UpdateProfileSchema, db: Session = Depends(get_db)):
    """
    Actualiza perfil y direcciones mediante Stored Procedure `sp_user_update_profile`.
    """
    addr_json = json.dumps([a.model_dump() for a in data.addresses]) if data.addresses is not None else None

    res = call_sp(
        db,
        "SELECT sp_user_update_profile(:email, :name, :doc_type, :doc_number, :phone, :addresses::jsonb)",
        {
            "email": email,
            "name": data.name,
            "doc_type": data.docType,
            "doc_number": data.docNumber,
            "phone": data.phone,
            "addresses": addr_json
        }
    )

    if not res or not res.get("success"):
        raise HTTPException(status_code=404, detail=res.get("message", "Usuario no encontrado") if res else "Error actualizando perfil.")

    return res
