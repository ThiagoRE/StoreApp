import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, Numeric, Text, DateTime, ForeignKey, BigInteger, JSON, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class UserModel(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    doc_type = Column(String(20), default="CC")
    doc_number = Column(String(50), nullable=False)
    phone = Column(String(50))
    role = Column(String(50), default="CUSTOMER")
    
    # Cumplimiento Ley de Hábeas Data (Ley 1581 de 2012)
    habeas_data_accepted = Column(Boolean, default=True)
    habeas_data_accepted_at = Column(DateTime, default=datetime.utcnow)
    habeas_data_ip = Column(String(100), nullable=True)

    # Perfil y Direcciones del cliente
    addresses = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    workshops = relationship("WorkshopModel", back_populates="user", cascade="all, delete-orphan")
    orders = relationship("OrderModel", back_populates="customer")

class WorkshopModel(Base):
    __tablename__ = "workshops"
    __table_args__ = (
        Index("idx_workshops_nit_status", "nit", "status"),
        Index("idx_workshops_sponsor_priority", "is_sponsored", "sponsor_priority"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    nit = Column(String(50), unique=True, nullable=False)
    razon_social = Column(String(255), nullable=False)
    brand_name = Column(String(255), nullable=False)
    brand_logo = Column(String(500), nullable=True)
    slogan = Column(String(255), nullable=True)
    direccion = Column(String(255), nullable=False)
    telefono = Column(String(50), nullable=False)
    email = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=True)
    city = Column(String(100), default="Medellín")
    department = Column(String(100), default="Antioquia")
    installed_capacity_units = Column(Integer, default=5000)
    quality_score = Column(Float, default=4.8)
    esg_score = Column(Float, default=95.0)
    is_sponsored = Column(Boolean, default=False)
    sponsor_priority = Column(Integer, default=0)
    sponsor_tier = Column(String(50), default="FREE")
    sponsor_expires_at = Column(DateTime, nullable=True)
    status = Column(String(50), default="ACTIVE")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("UserModel", back_populates="workshops")

class OrderModel(Base):
    __tablename__ = "orders"
    __table_args__ = (
        Index("idx_orders_customer_status", "customer_email", "status"),
        Index("idx_orders_created_at", "created_at"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    customer_name = Column(String(255), nullable=False)
    customer_email = Column(String(255), nullable=False)
    shipping_address = Column(Text, nullable=False)
    city = Column(String(100), default="Bogotá D.C.")
    total_amount = Column(Numeric(12, 2), nullable=False)
    status = Column(String(50), default="Pendiente")
    tracking_number = Column(String(100))
    carrier = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    customer = relationship("UserModel", back_populates="orders")
    items = relationship("OrderItemModel", back_populates="order", cascade="all, delete-orphan")
    payments = relationship("PaymentModel", back_populates="order", cascade="all, delete-orphan")

class OrderItemModel(Base):
    __tablename__ = "order_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"))
    product_mongo_id = Column(String(100), nullable=False)
    product_name = Column(String(255), nullable=False)
    product_image = Column(String(500), nullable=True)
    size = Column(String(20), nullable=False)
    quantity = Column(Integer, default=1)
    unit_price = Column(Numeric(12, 2), nullable=False)
    total_price = Column(Numeric(12, 2), nullable=False)

    order = relationship("OrderModel", back_populates="items")

class PaymentModel(Base):
    __tablename__ = "payments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"))
    wompi_transaction_id = Column(String(255), unique=True, nullable=True)
    payment_method = Column(String(50), nullable=False)
    amount_in_cents = Column(BigInteger, nullable=False)
    currency = Column(String(10), default="COP")
    status = Column(String(50), default="PENDING")
    wompi_reference = Column(String(255), unique=True, nullable=False)
    signature = Column(String(255))
    raw_response = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    order = relationship("OrderModel", back_populates="payments")

class WorkshiftLogModel(Base):
    __tablename__ = "workshift_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workshop_id = Column(UUID(as_uuid=True), ForeignKey("workshops.id", ondelete="CASCADE"), nullable=False)
    operator_id = Column(String(100), nullable=False)
    shift_hours = Column(Float, default=8.0)
    cost_per_minute_cop = Column(Numeric(10, 2), default=450.0)
    total_labor_cost_cop = Column(Numeric(12, 2), nullable=False)
    units_completed = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class ESGMetricModel(Base):
    __tablename__ = "esg_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workshop_id = Column(UUID(as_uuid=True), ForeignKey("workshops.id", ondelete="CASCADE"), nullable=False)
    energy_kwh = Column(Float, default=120.5)
    water_usage_liters = Column(Float, default=450.0)
    fair_wage_certified = Column(Boolean, default=True)
    recycled_fabric_percent = Column(Float, default=35.0)
    overall_esg_score = Column(Float, default=95.0)
    created_at = Column(DateTime, default=datetime.utcnow)

class CarrierRateModel(Base):
    __tablename__ = "carrier_rates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    carrier_name = Column(String(100), unique=True, nullable=False)
    carrier_type = Column(String(100), nullable=False)
    base_fee_cop = Column(Numeric(12, 2), nullable=False)
    price_per_kg_cop = Column(Numeric(12, 2), nullable=False)
    estimated_days = Column(Integer, nullable=False)
    coverage = Column(String(255), nullable=False)
    status = Column(String(50), default="ACTIVE")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


