import json
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db, call_sp

router = APIRouter(prefix="/orders", tags=["Orders & Checkout (PostgreSQL SP)"])

class OrderItemSchema(BaseModel):
    productId: str
    description: str
    size: str
    quantity: int
    price: float
    image: Optional[str] = None

class CreateOrderSchema(BaseModel):
    customerName: str
    customerEmail: str
    shippingAddress: str
    city: Optional[str] = settings.DEFAULT_CITY
    carrier: Optional[str] = settings.DEFAULT_CARRIER
    items: List[OrderItemSchema]
    totalAmount: float

class UpdateOrderStatusSchema(BaseModel):
    status: str
    novelty: Optional[Dict[str, Any]] = None

@router.post("/", status_code=201)
async def create_order(order_data: CreateOrderSchema, db: Session = Depends(get_db)):
    """
    Creación de orden compuesta (pedido e ítems) mediante Stored Procedure `sp_order_create`.
    """
    try:
        items_json = json.dumps([i.model_dump() for i in order_data.items])

        res = call_sp(
            db,
            """SELECT sp_order_create(
                :customer_email, :customer_name, :shipping_address,
                :city, :carrier, :total_amount, :items_json::jsonb
            )""",
            {
                "customer_email": order_data.customerEmail,
                "customer_name": order_data.customerName,
                "shipping_address": order_data.shippingAddress,
                "city": order_data.city or settings.DEFAULT_CITY,
                "carrier": order_data.carrier or settings.DEFAULT_CARRIER,
                "total_amount": order_data.totalAmount,
                "items_json": items_json
            }
        )

        if not res or not res.get("success"):
            raise HTTPException(status_code=500, detail="Error creando la orden mediante Stored Procedure")

        # Publicar evento asíncrono CQRS
        try:
            from app.events.event_bus import event_bus
            await event_bus.publish("ORDER_CREATED", {
                "orderId": res["orderId"],
                "customerEmail": order_data.customerEmail,
                "totalAmount": order_data.totalAmount
            })
        except Exception as e:
            print(f"Aviso CQRS: {e}")

        return res

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creando el pedido: {str(e)}")

@router.get("/")
async def list_orders(db: Session = Depends(get_db)):
    """Listado completo de órdenes mediante Stored Procedure `sp_order_list_all`."""
    res = call_sp(db, "SELECT sp_order_list_all()")
    return res or []

@router.get("/customer/{email}")
async def list_orders_by_customer(email: str, db: Session = Depends(get_db)):
    """Listado de órdenes por cliente mediante Stored Procedure `sp_order_list_by_customer`."""
    res = call_sp(db, "SELECT sp_order_list_by_customer(:email)", {"email": email})
    return res or []

@router.get("/{order_id}")
async def get_order(order_id: str, db: Session = Depends(get_db)):
    """Obtiene detalle de orden mediante Stored Procedure `sp_order_get_by_id`."""
    res = call_sp(db, "SELECT sp_order_get_by_id(:id)", {"id": order_id})
    if not res or not res.get("success"):
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return res["order"]

@router.patch("/{order_id}/status")
async def update_order_status(order_id: str, data: UpdateOrderStatusSchema, db: Session = Depends(get_db)):
    """Actualiza estado de orden mediante Stored Procedure `sp_order_update_status`."""
    res = call_sp(db, "SELECT sp_order_update_status(:id, :status)", {"id": order_id, "status": data.status})
    if not res or not res.get("success"):
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return res["order"]
