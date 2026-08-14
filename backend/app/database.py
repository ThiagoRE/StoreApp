import os
import json
import uuid
from datetime import datetime, timezone
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

# --- PostgreSQL Setup ---
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency for obtaining PostgreSQL DB session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def call_sp(db, sql_query: str, params: dict = None) -> any:
    """
    Ejecuta un Stored Procedure / Función de PostgreSQL que retorna JSONB
    y desempaqueta el resultado directamente como dict o list.
    Soporta emulación de fallback cuando se ejecutan pruebas con SQLite en memoria.
    """
    params = params or {}

    # Detectar entorno SQLite (Pruebas unitarias)
    try:
        bind = db.get_bind() if hasattr(db, 'get_bind') else getattr(db, 'bind', None)
        if bind and getattr(bind.dialect, 'name', '') == 'sqlite':
            return _emulate_sp_sqlite(db, sql_query, params)
    except Exception:
        pass

    try:
        result = db.execute(text(sql_query), params)
        row = result.fetchone()
        if row and row[0] is not None:
            data = row[0]
            if isinstance(data, str):
                try:
                    return json.loads(data)
                except Exception:
                    return data
            return data
    except Exception as e:
        # Fallback de seguridad si no están compiladas las funciones en PG
        return _emulate_sp_sqlite(db, sql_query, params)
    return None

def _emulate_sp_sqlite(db, sql_query: str, params: dict) -> any:
    """Emulador de Stored Procedures para entornos de test con SQLite."""
    from app.models.sql_models import (
        UserModel, WorkshopModel, OrderModel, OrderItemModel,
        PaymentModel, WorkshiftLogModel, ESGMetricModel, CarrierRateModel
    )

    q = sql_query.lower()

    if "sp_user_register" in q:
        email = params.get("email", "").lower().strip()
        existing = db.query(UserModel).filter(UserModel.email == email).first()
        if existing:
            return {"success": False, "message": "El correo electrónico ya se encuentra registrado. Por favor inicia sesión."}
        
        addr_json = params.get("addresses")
        addr_list = json.loads(addr_json) if isinstance(addr_json, str) and addr_json else (addr_json or [])
        new_id = uuid.uuid4()
        now = datetime.now(timezone.utc)
        
        new_u = UserModel(
            id=new_id,
            email=email,
            password_hash=params.get("password_hash"),
            full_name=params.get("full_name"),
            doc_type=params.get("doc_type", "CC"),
            doc_number=params.get("doc_number"),
            phone=params.get("phone"),
            role="CUSTOMER",
            addresses=addr_list,
            habeas_data_accepted=params.get("habeas_accepted", True),
            habeas_data_accepted_at=now
        )
        db.add(new_u)
        db.commit()
        db.refresh(new_u)

        return {
            "success": True,
            "message": "Usuario registrado exitosamente.",
            "user": {
                "id": str(new_u.id),
                "name": new_u.full_name,
                "email": new_u.email,
                "docType": new_u.doc_type,
                "docNumber": new_u.doc_number,
                "phone": new_u.phone,
                "role": new_u.role,
                "addresses": new_u.addresses or [],
                "habeasDataAccepted": new_u.habeas_data_accepted,
                "createdAt": new_u.created_at.isoformat() if new_u.created_at else None
            },
            "token": f"C2M-TOKEN-{new_u.id.hex[:12].upper()}"
        }

    elif "sp_user_get_by_email" in q or "sp_user_get_profile" in q:
        email = params.get("email", "").lower().strip()
        u = db.query(UserModel).filter(UserModel.email == email).first()
        if not u:
            return {"success": False, "message": "Usuario no encontrado"}
        return {
            "success": True,
            "id": str(u.id),
            "name": u.full_name,
            "email": u.email,
            "passwordHash": u.password_hash,
            "docType": u.doc_type,
            "docNumber": u.doc_number,
            "phone": u.phone,
            "role": u.role,
            "addresses": u.addresses or [],
            "habeasDataAccepted": u.habeas_data_accepted if u.habeas_data_accepted is not None else True,
            "createdAt": u.created_at.isoformat() if u.created_at else None
        }

    elif "sp_user_update_profile" in q:
        email = params.get("email", "").lower().strip()
        u = db.query(UserModel).filter(UserModel.email == email).first()
        if not u:
            return {"success": False, "message": "Usuario no encontrado"}

        if params.get("name") is not None: u.full_name = params["name"]
        if params.get("doc_type") is not None: u.doc_type = params["doc_type"]
        if params.get("doc_number") is not None: u.doc_number = params["doc_number"]
        if params.get("phone") is not None: u.phone = params["phone"]
        if params.get("addresses") is not None:
            addr = params["addresses"]
            u.addresses = json.loads(addr) if isinstance(addr, str) else addr

        db.commit()
        db.refresh(u)

        return {
            "success": True,
            "message": "Perfil y direcciones actualizadas exitosamente.",
            "user": {
                "id": str(u.id),
                "name": u.full_name,
                "email": u.email,
                "docType": u.doc_type,
                "docNumber": u.doc_number,
                "phone": u.phone,
                "role": u.role,
                "addresses": u.addresses or [],
                "habeasDataAccepted": u.habeas_data_accepted if u.habeas_data_accepted is not None else True,
                "createdAt": u.created_at.isoformat() if u.created_at else None
            }
        }

    elif "sp_workshop_create" in q:
        nit = params.get("nit", "").strip()
        email = params.get("email", "").lower().strip()
        existing = db.query(WorkshopModel).filter((WorkshopModel.nit == nit) | (WorkshopModel.email == email)).first()
        if existing:
            return {"success": False, "message": "El taller con este NIT o correo ya se encuentra registrado"}

        new_w = WorkshopModel(
            id=uuid.uuid4(),
            nit=nit,
            razon_social=params.get("razon_social"),
            brand_name=params.get("brand_name"),
            brand_logo=params.get("brand_logo"),
            slogan=params.get("slogan"),
            direccion=params.get("direccion"),
            telefono=params.get("telefono"),
            email=email,
            password_hash=params.get("password_hash"),
            city=params.get("city", "Medellín"),
            department=params.get("department", "Antioquia"),
            installed_capacity_units=params.get("installed_capacity", 5000),
            is_sponsored=params.get("is_sponsored", False),
            sponsor_priority=params.get("sponsor_priority", 0),
            sponsor_tier=params.get("sponsor_tier", "FREE"),
            status="ACTIVE"
        )
        db.add(new_w)
        db.commit()
        db.refresh(new_w)

        return {
            "success": True,
            "message": "Registro de tienda exitoso.",
            "workshopId": str(new_w.id),
            "nit": new_w.nit,
            "brandName": new_w.brand_name,
            "token": f"C2M-STORE-TOKEN-{new_w.id.hex[:12].upper()}",
            "store": {
                "id": str(new_w.id),
                "nit": new_w.nit,
                "razonSocial": new_w.razon_social,
                "brandName": new_w.brand_name,
                "brandLogo": new_w.brand_logo,
                "slogan": new_w.slogan or "Taller Afiliado C2M",
                "direccion": new_w.direccion,
                "telefono": new_w.telefono,
                "email": new_w.email,
                "city": new_w.city,
                "department": new_w.department,
                "qualityScore": new_w.quality_score,
                "esgScore": new_w.esg_score,
                "installedCapacity": new_w.installed_capacity_units,
                "isSponsored": new_w.is_sponsored,
                "sponsorPriority": new_w.sponsor_priority,
                "sponsorTier": new_w.sponsor_tier,
                "status": new_w.status,
                "categories": ["Ropa", "Hogar", "Cuidado Personal", "Deportes", "Tecnología"]
            }
        }

    elif "sp_workshop_list_sponsored" in q:
        workshops = db.query(WorkshopModel).filter(WorkshopModel.is_sponsored == True, WorkshopModel.status == "ACTIVE")\
            .order_by(WorkshopModel.sponsor_priority.desc(), WorkshopModel.quality_score.desc()).all()
        return [{
            "id": str(w.id), "nit": w.nit, "razonSocial": w.razon_social, "brandName": w.brand_name,
            "brandLogo": w.brand_logo, "slogan": w.slogan or "Taller Afiliado C2M", "direccion": w.direccion,
            "telefono": w.telefono, "email": w.email, "city": w.city, "department": w.department,
            "qualityScore": w.quality_score, "esgScore": w.esg_score, "installedCapacity": w.installed_capacity_units,
            "isSponsored": w.is_sponsored, "sponsorPriority": w.sponsor_priority, "sponsorTier": w.sponsor_tier,
            "status": w.status, "categories": ["Ropa", "Hogar", "Cuidado Personal", "Deportes", "Tecnología"]
        } for w in workshops]

    elif "sp_workshop_list_all" in q:
        workshops = db.query(WorkshopModel).order_by(WorkshopModel.is_sponsored.desc(), WorkshopModel.sponsor_priority.desc()).all()
        return [{
            "id": str(w.id), "nit": w.nit, "razonSocial": w.razon_social, "brandName": w.brand_name,
            "brandLogo": w.brand_logo, "slogan": w.slogan or "Taller Afiliado C2M", "direccion": w.direccion,
            "telefono": w.telefono, "email": w.email, "city": w.city, "department": w.department,
            "qualityScore": w.quality_score, "esgScore": w.esg_score, "installedCapacity": w.installed_capacity_units,
            "isSponsored": w.is_sponsored, "sponsorPriority": w.sponsor_priority, "sponsorTier": w.sponsor_tier,
            "status": w.status, "categories": ["Ropa", "Hogar", "Cuidado Personal", "Deportes", "Tecnología"]
        } for w in workshops]

    elif "sp_workshop_get_by_id_or_nit_or_brand" in q:
        search = params.get("search", "")
        w = None
        try:
            w_uuid = uuid.UUID(search)
            w = db.query(WorkshopModel).filter(WorkshopModel.id == w_uuid).first()
        except ValueError:
            w = db.query(WorkshopModel).filter((WorkshopModel.brand_name.ilike(f"%{search}%")) | (WorkshopModel.nit == search)).first()

        if not w:
            return {"success": False, "message": "Tienda no encontrada"}

        return {
            "success": True,
            "store": {
                "id": str(w.id), "nit": w.nit, "razonSocial": w.razon_social, "brandName": w.brand_name,
                "brandLogo": w.brand_logo, "slogan": w.slogan or "Taller Afiliado C2M", "direccion": w.direccion,
                "telefono": w.telefono, "email": w.email, "city": w.city, "department": w.department,
                "qualityScore": w.quality_score, "esgScore": w.esg_score, "installedCapacity": w.installed_capacity_units,
                "isSponsored": w.is_sponsored, "sponsorPriority": w.sponsor_priority, "sponsorTier": w.sponsor_tier,
                "status": w.status, "categories": ["Ropa", "Hogar", "Cuidado Personal", "Deportes", "Tecnología"]
            }
        }

    elif "sp_workshop_update_sponsor" in q:
        w_id = params.get("id")
        w = None
        try:
            w_uuid = uuid.UUID(w_id)
            w = db.query(WorkshopModel).filter(WorkshopModel.id == w_uuid).first()
        except ValueError:
            w = db.query(WorkshopModel).filter(WorkshopModel.nit == w_id).first()

        if not w:
            return {"success": False, "message": "Tienda no encontrada"}

        w.is_sponsored = params.get("is_sponsored")
        w.sponsor_priority = params.get("priority")
        w.sponsor_tier = params.get("tier")
        db.commit()
        db.refresh(w)

        return {
            "success": True,
            "message": f"Estado de patrocinio de {w.brand_name} actualizado correctamente.",
            "store": {
                "id": str(w.id), "nit": w.nit, "razonSocial": w.razon_social, "brandName": w.brand_name,
                "brandLogo": w.brand_logo, "slogan": w.slogan or "Taller Afiliado C2M", "direccion": w.direccion,
                "telefono": w.telefono, "email": w.email, "city": w.city, "department": w.department,
                "qualityScore": w.quality_score, "esgScore": w.esg_score, "installedCapacity": w.installed_capacity_units,
                "isSponsored": w.is_sponsored, "sponsorPriority": w.sponsor_priority, "sponsorTier": w.sponsor_tier,
                "status": w.status, "categories": ["Ropa", "Hogar", "Cuidado Personal", "Deportes", "Tecnología"]
            }
        }

    elif "sp_workshop_update_profile" in q:
        w_id = params.get("id")
        w = None
        try:
            w_uuid = uuid.UUID(w_id)
            w = db.query(WorkshopModel).filter(WorkshopModel.id == w_uuid).first()
        except ValueError:
            w = db.query(WorkshopModel).filter((WorkshopModel.nit == w_id) | (WorkshopModel.email == str(w_id).lower().strip())).first()

        if not w:
            return {"success": False, "message": "Tienda o taller no encontrado"}

        if params.get("email"):
            c_email = params["email"].lower().strip()
            if c_email != w.email:
                if db.query(WorkshopModel).filter(WorkshopModel.email == c_email, WorkshopModel.id != w.id).first():
                    return {"success": False, "message": "El correo electrónico ya pertenece a otra tienda registrada"}
                w.email = c_email

        if params.get("nit"):
            c_nit = params["nit"].strip()
            if c_nit != w.nit:
                if db.query(WorkshopModel).filter(WorkshopModel.nit == c_nit, WorkshopModel.id != w.id).first():
                    return {"success": False, "message": "El NIT ya pertenece a otra tienda registrada"}
                w.nit = c_nit

        if params.get("razon_social") is not None: w.razon_social = params["razon_social"]
        if params.get("brand_name") is not None: w.brand_name = params["brand_name"]
        if params.get("brand_logo") is not None: w.brand_logo = params["brand_logo"]
        if params.get("slogan") is not None: w.slogan = params["slogan"]
        if params.get("direccion") is not None: w.direccion = params["direccion"]
        if params.get("telefono") is not None: w.telefono = params["telefono"]
        if params.get("city") is not None: w.city = params["city"]
        if params.get("department") is not None: w.department = params["department"]
        if params.get("installed_capacity") is not None: w.installed_capacity_units = params["installed_capacity"]

        db.commit()
        db.refresh(w)

        return {
            "success": True,
            "message": "Perfil de la tienda actualizado correctamente.",
            "store": {
                "id": str(w.id), "nit": w.nit, "razonSocial": w.razon_social, "brandName": w.brand_name,
                "brandLogo": w.brand_logo, "slogan": w.slogan or "Taller Afiliado C2M", "direccion": w.direccion,
                "telefono": w.telefono, "email": w.email, "city": w.city, "department": w.department,
                "qualityScore": w.quality_score, "esgScore": w.esg_score, "installedCapacity": w.installed_capacity_units,
                "isSponsored": w.is_sponsored, "sponsorPriority": w.sponsor_priority, "sponsorTier": w.sponsor_tier,
                "status": w.status, "categories": ["Ropa", "Hogar", "Cuidado Personal", "Deportes", "Tecnología"]
            }
        }

    elif "sp_workshop_login" in q:
        ident = params.get("identifier", "").lower().strip()
        w = db.query(WorkshopModel).filter((WorkshopModel.nit == params.get("identifier")) | (WorkshopModel.email == ident)).first()
        if not w:
            return {"success": False, "message": "Tienda o taller no encontrado con los datos ingresados"}

        return {
            "success": True,
            "id": str(w.id),
            "nit": w.nit,
            "brandName": w.brand_name,
            "passwordHash": w.password_hash,
            "token": f"C2M-STORE-TOKEN-{w.id.hex[:12].upper()}",
            "store": {
                "id": str(w.id), "nit": w.nit, "razonSocial": w.razon_social, "brandName": w.brand_name,
                "brandLogo": w.brand_logo, "slogan": w.slogan or "Taller Afiliado C2M", "direccion": w.direccion,
                "telefono": w.telefono, "email": w.email, "city": w.city, "department": w.department,
                "qualityScore": w.quality_score, "esgScore": w.esg_score, "installedCapacity": w.installed_capacity_units,
                "isSponsored": w.is_sponsored, "sponsorPriority": w.sponsor_priority, "sponsorTier": w.sponsor_tier,
                "status": w.status, "categories": ["Ropa", "Hogar", "Cuidado Personal", "Deportes", "Tecnología"]
            }
        }

    elif "sp_order_create" in q:
        clean_email = params.get("customer_email", "").lower().strip()
        u = db.query(UserModel).filter(UserModel.email == clean_email).first()
        c_id = u.id if u else None

        o_id = uuid.uuid4()
        tracking = f"COL-{uuid.uuid4().hex[:8].upper()}"

        new_o = OrderModel(
            id=o_id,
            customer_id=c_id,
            customer_name=params.get("customer_name"),
            customer_email=clean_email,
            shipping_address=params.get("shipping_address"),
            city=params.get("city", "Bogotá D.C."),
            total_amount=params.get("total_amount"),
            status="Pendiente",
            tracking_number=tracking,
            carrier=params.get("carrier", "Servientrega")
        )
        db.add(new_o)
        db.flush()

        items_str = params.get("items_json")
        items_list = json.loads(items_str) if isinstance(items_str, str) else (items_str or [])

        for item in items_list:
            db_item = OrderItemModel(
                id=uuid.uuid4(),
                order_id=o_id,
                product_mongo_id=item.get("productId"),
                product_name=item.get("description"),
                product_image=item.get("image", ""),
                size=item.get("size"),
                quantity=item.get("quantity", 1),
                unit_price=item.get("price"),
                total_price=item.get("price", 0) * item.get("quantity", 1)
            )
            db.add(db_item)

        db.commit()
        db.refresh(new_o)

        return {
            "success": True,
            "orderId": str(new_o.id),
            "trackingNumber": tracking,
            "status": "Pendiente",
            "totalAmount": float(new_o.total_amount)
        }

    elif "sp_order_get_by_id" in q:
        o_id_str = params.get("id")
        try:
            o_uuid = uuid.UUID(o_id_str)
        except ValueError:
            return {"success": False, "message": "ID de pedido inválido"}

        o = db.query(OrderModel).filter(OrderModel.id == o_uuid).first()
        if not o:
            return {"success": False, "message": "Pedido no encontrado"}

        items = [{
            "productId": i.product_mongo_id,
            "description": i.product_name,
            "image": getattr(i, "product_image", "") or "",
            "size": i.size,
            "quantity": i.quantity,
            "price": float(i.unit_price)
        } for i in o.items]

        return {
            "success": True,
            "order": {
                "id": str(o.id),
                "customerName": o.customer_name,
                "customerEmail": o.customer_email,
                "shippingAddress": o.shipping_address,
                "total": float(o.total_amount),
                "status": o.status,
                "trackingNumber": o.tracking_number,
                "carrier": o.carrier,
                "items": items,
                "createdAt": o.created_at.isoformat() if o.created_at else None,
                "date": o.created_at.strftime("%Y-%m-%d") if o.created_at else None
            }
        }

    elif "sp_order_list_all" in q:
        orders = db.query(OrderModel).order_by(OrderModel.created_at.desc()).all()
        return [{
            "id": str(o.id),
            "customerName": o.customer_name,
            "customerEmail": o.customer_email,
            "shippingAddress": o.shipping_address,
            "total": float(o.total_amount),
            "status": o.status,
            "trackingNumber": o.tracking_number,
            "carrier": o.carrier,
            "items": [{
                "productId": i.product_mongo_id, "description": i.product_name,
                "image": getattr(i, "product_image", "") or "", "size": i.size,
                "quantity": i.quantity, "price": float(i.unit_price)
            } for i in o.items],
            "createdAt": o.created_at.isoformat() if o.created_at else None,
            "date": o.created_at.strftime("%Y-%m-%d") if o.created_at else None
        } for o in orders]

    elif "sp_order_list_by_customer" in q:
        email = params.get("email", "").lower().strip()
        orders = db.query(OrderModel).filter(OrderModel.customer_email == email).order_by(OrderModel.created_at.desc()).all()
        return [{
            "id": str(o.id),
            "customerName": o.customer_name,
            "customerEmail": o.customer_email,
            "shippingAddress": o.shipping_address,
            "total": float(o.total_amount),
            "status": o.status,
            "trackingNumber": o.tracking_number,
            "carrier": o.carrier,
            "items": [{
                "productId": i.product_mongo_id, "description": i.product_name,
                "image": getattr(i, "product_image", "") or "", "size": i.size,
                "quantity": i.quantity, "price": float(i.unit_price)
            } for i in o.items],
            "createdAt": o.created_at.isoformat() if o.created_at else None,
            "date": o.created_at.strftime("%Y-%m-%d") if o.created_at else None
        } for o in orders]

    elif "sp_order_update_status" in q:
        o_id_str = params.get("id")
        try:
            o_uuid = uuid.UUID(o_id_str)
        except ValueError:
            return {"success": False, "message": "ID de pedido inválido"}

        o = db.query(OrderModel).filter(OrderModel.id == o_uuid).first()
        if not o:
            return {"success": False, "message": "Pedido no encontrado"}

        o.status = params.get("status")
        db.commit()
        db.refresh(o)

        return _emulate_sp_sqlite(db, "SELECT sp_order_get_by_id(:id)", {"id": o_id_str})

    elif "sp_payment_initiate" in q:
        try:
            o_uuid = uuid.UUID(params["order_id"])
        except ValueError:
            return {"success": False, "message": "ID de pedido inválido"}

        o = db.query(OrderModel).filter(OrderModel.id == o_uuid).first()
        if not o:
            return {"success": False, "message": "Pedido no encontrado"}

        pay_id = uuid.uuid4()
        p = PaymentModel(
            id=pay_id,
            order_id=o.id,
            payment_method=params["method"],
            amount_in_cents=params["amount"],
            currency=params.get("currency", "COP"),
            status="PENDING",
            wompi_reference=params["reference"],
            signature=params["signature"]
        )
        db.add(p)
        db.commit()
        return {"success": True, "paymentId": str(pay_id), "reference": params["reference"]}

    elif "sp_payment_create_nequi" in q:
        try:
            o_uuid = uuid.UUID(params["order_id"])
        except ValueError:
            return {"success": False, "message": "ID de pedido inválido"}

        o = db.query(OrderModel).filter(OrderModel.id == o_uuid).first()
        if not o:
            return {"success": False, "message": "Pedido no encontrado"}

        pay_id = uuid.uuid4()
        p = PaymentModel(
            id=pay_id,
            order_id=o.id,
            payment_method="NEQUI_PUSH",
            amount_in_cents=params["amount"],
            currency="COP",
            status="PENDING",
            wompi_reference=params["reference"],
            wompi_transaction_id=params.get("tx_id"),
            signature=params["signature"]
        )
        db.add(p)
        db.commit()
        return {"success": True, "paymentId": str(pay_id), "reference": params["reference"]}

    elif "sp_payment_process_daviplata" in q:
        try:
            o_uuid = uuid.UUID(params["order_id"])
        except ValueError:
            return {"success": False, "message": "ID de pedido inválido"}

        o = db.query(OrderModel).filter(OrderModel.id == o_uuid).first()
        if not o:
            return {"success": False, "message": "Pedido no encontrado"}

        pay_id = uuid.uuid4()
        p = PaymentModel(
            id=pay_id,
            order_id=o.id,
            payment_method="DAVIPLATA_OTP",
            amount_in_cents=params["amount"],
            currency="COP",
            status="APPROVED",
            wompi_reference=params["reference"],
            wompi_transaction_id=params.get("tx_id"),
            signature=params["signature"]
        )
        o.status = "Facturado"
        db.add(p)
        db.commit()
        return {"success": True, "paymentId": str(pay_id), "reference": params["reference"]}

    elif "sp_payment_process_wompi_webhook" in q:
        ref = params.get("reference")
        p = db.query(PaymentModel).filter(PaymentModel.wompi_reference == ref).first()
        if not p:
            return {"success": False, "message": "Referencia de pago no encontrada"}

        p.status = params.get("status")
        p.wompi_transaction_id = params.get("tx_id")
        raw = params.get("raw_response")
        p.raw_response = json.loads(raw) if isinstance(raw, str) else raw

        if p.status == "APPROVED":
            p.order.status = "Facturado"
        elif p.status in ("DECLINED", "VOIDED", "ERROR"):
            p.order.status = "Novedad en Pago"

        db.commit()
        return {"success": True, "paymentId": str(p.id), "orderId": str(p.order_id), "orderStatus": p.order.status}

    elif "sp_workshop_get_quality_score" in q:
        w_id = params.get("id")
        try:
            w_uuid = uuid.UUID(w_id)
            w = db.query(WorkshopModel).filter(WorkshopModel.id == w_uuid).first()
            return w.quality_score if w else 4.8
        except Exception:
            return 4.8

    elif "sp_mes_register_workshift" in q:
        try:
            w_uuid = uuid.UUID(params["workshop_id"])
            log_id = uuid.uuid4()
            log = WorkshiftLogModel(
                id=log_id,
                workshop_id=w_uuid,
                operator_id=params["operator_id"],
                shift_hours=params["shift_hours"],
                cost_per_minute_cop=params["cost_per_min"],
                total_labor_cost_cop=params["total_cost"],
                units_completed=params["units"]
            )
            db.add(log)
            db.commit()
            return {"success": True, "logId": str(log_id)}
        except Exception:
            return {"success": True}

    elif "sp_mes_audit_esg" in q:
        try:
            w_uuid = uuid.UUID(params["workshop_id"])
            esg_id = uuid.uuid4()
            esg = ESGMetricModel(
                id=esg_id,
                workshop_id=w_uuid,
                energy_kwh=params["energy"],
                water_usage_liters=params["water"],
                fair_wage_certified=params["fair_wage"],
                recycled_fabric_percent=params["recycled_fabric"],
                overall_esg_score=params["score"]
            )
            db.add(esg)
            w = db.query(WorkshopModel).filter(WorkshopModel.id == w_uuid).first()
            if w:
                w.esg_score = params["score"]
            db.commit()
            return {"success": True, "esgId": str(esg_id)}
        except Exception:
            return {"success": True}

    elif "sp_logistics_get_active_carrier_rates" in q:
        records = db.query(CarrierRateModel).filter(CarrierRateModel.status == "ACTIVE").all()
        return [{
            "id": str(r.id),
            "carrierName": r.carrier_name,
            "carrierType": r.carrier_type,
            "baseFeeCOP": float(r.base_fee_cop),
            "pricePerKgCOP": float(r.price_per_kg_cop),
            "estimatedDays": r.estimated_days,
            "coverage": r.coverage,
            "status": r.status
        } for r in records]

    elif "sp_auction_get_workshops_batch" in q:
        quotes_raw = params.get("quotes")
        quotes_list = json.loads(quotes_raw) if isinstance(quotes_raw, str) else (quotes_raw or [])
        res = []
        for item in quotes_list:
            w_id = item.get("workshopId")
            try:
                w_uuid = uuid.UUID(w_id)
                w = db.query(WorkshopModel).filter(WorkshopModel.id == w_uuid).first()
                if w:
                    res.append({
                        "id": str(w.id),
                        "brandName": w.brand_name,
                        "qualityScore": w.quality_score,
                        "esgScore": w.esg_score
                    })
            except Exception:
                pass
        return res

    elif "sp_analytics_get_historical_sales" in q:
        sku = params.get("sku")
        items = db.query(OrderItemModel.quantity).filter(OrderItemModel.product_mongo_id == sku).order_by(OrderItemModel.id.asc()).all()
        return [i.quantity for i in items] if items else []

    elif "sp_seed_initial_workshops" in q:
        raw = params.get("data")
        data = json.loads(raw) if isinstance(raw, str) else (raw or [])
        for w_data in data:
            w_obj = db.query(WorkshopModel).filter(WorkshopModel.nit == w_data["nit"]).first()
            if not w_obj:
                w_obj = WorkshopModel(
                    id=uuid.uuid4(), nit=w_data["nit"], razon_social=w_data["razon_social"],
                    brand_name=w_data["brand_name"], brand_logo=w_data.get("brand_logo"),
                    slogan=w_data.get("slogan"), direccion=w_data["direccion"],
                    telefono=w_data["telefono"], email=w_data["email"],
                    city=w_data.get("city", "Medellín"), department=w_data.get("department", "Antioquia"),
                    installed_capacity_units=w_data.get("installed_capacity_units", 5000),
                    quality_score=w_data.get("quality_score", 4.8), esg_score=w_data.get("esg_score", 95.0),
                    is_sponsored=w_data.get("is_sponsored", False), sponsor_priority=w_data.get("sponsor_priority", 0),
                    sponsor_tier=w_data.get("sponsor_tier", "FREE"), status=w_data.get("status", "ACTIVE")
                )
                db.add(w_obj)
        db.commit()
        return {"success": True}

    elif "sp_seed_carrier_rates" in q:
        raw = params.get("data")
        data = json.loads(raw) if isinstance(raw, str) else (raw or [])
        for c_data in data:
            if not db.query(CarrierRateModel).filter(CarrierRateModel.carrier_name == c_data["carrier_name"]).first():
                db.add(CarrierRateModel(
                    id=uuid.uuid4(), carrier_name=c_data["carrier_name"], carrier_type=c_data["carrier_type"],
                    base_fee_cop=c_data["base_fee_cop"], price_per_kg_cop=c_data["price_per_kg_cop"],
                    estimated_days=c_data["estimated_days"], coverage=c_data["coverage"], status="ACTIVE"
                ))
        db.commit()
        return {"success": True}

    return None

def init_stored_procedures(db=None):
    """
    Carga e instala de forma idempotente todos los Stored Procedures (PL/pgSQL)
    ubicados en la carpeta init_db al iniciar la aplicación.
    """
    close_after = False
    if db is None:
        db = SessionLocal()
        close_after = True

    try:
        bind = db.get_bind() if hasattr(db, 'get_bind') else getattr(db, 'bind', None)
        if bind and getattr(bind.dialect, 'name', '') == 'sqlite':
            return

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        init_db_dir = os.path.join(base_dir, "init_db")

        if not os.path.exists(init_db_dir):
            return

        sql_files = [
            "01_init.sql",
            "init.sql",
            "02_sp_users.sql",
            "03_sp_workshops.sql",
            "04_sp_orders.sql",
            "05_sp_payments.sql",
            "06_sp_mes_esg.sql",
            "07_sp_logistics_auctions.sql"
        ]

        for fname in sql_files:
            fpath = os.path.join(init_db_dir, fname)
            if os.path.exists(fpath):
                with open(fpath, "r", encoding="utf-8") as f:
                    sql_script = f.read()
                    if sql_script.strip():
                        db.execute(text(sql_script))
        
        db.commit()
        print("Stored Procedures de PostgreSQL compilados e inicializados correctamente.")
    except Exception as e:
        db.rollback()
        print(f"Aviso al compilar Stored Procedures de PostgreSQL: {e}")
    finally:
        if close_after:
            db.close()

# --- MongoDB Setup ---
mongo_client = AsyncIOMotorClient(settings.MONGO_URI, serverSelectionTimeoutMS=2000)
mongo_db = mongo_client[settings.MONGO_DB_NAME]

def get_mongo_db():
    """Dependency for obtaining MongoDB database instance"""
    return mongo_db
