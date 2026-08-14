-- Script de Inicialización PostgreSQL para Startup C2M Colombia

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tabla de Usuarios
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    doc_type VARCHAR(20) NOT NULL DEFAULT 'CC',
    doc_number VARCHAR(50) NOT NULL,
    phone VARCHAR(50),
    role VARCHAR(50) NOT NULL DEFAULT 'CUSTOMER', -- CUSTOMER, WORKSHOP, ADMIN
    habeas_data_accepted BOOLEAN DEFAULT TRUE,
    habeas_data_accepted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    habeas_data_ip VARCHAR(100),
    addresses JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Talleres Confeccionistas (Workshops)
CREATE TABLE IF NOT EXISTS workshops (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    nit VARCHAR(50) UNIQUE NOT NULL,
    razon_social VARCHAR(255) NOT NULL,
    brand_name VARCHAR(255) NOT NULL,
    brand_logo VARCHAR(500),
    slogan VARCHAR(255),
    direccion VARCHAR(255) NOT NULL,
    telefono VARCHAR(50) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255),
    city VARCHAR(100) NOT NULL DEFAULT 'Medellín',
    department VARCHAR(100) NOT NULL DEFAULT 'Antioquia',
    installed_capacity_units INT DEFAULT 5000,
    quality_score FLOAT DEFAULT 4.8,
    esg_score FLOAT DEFAULT 95.0,
    is_sponsored BOOLEAN DEFAULT FALSE,
    sponsor_priority INT DEFAULT 0,
    sponsor_tier VARCHAR(50) DEFAULT 'FREE',
    sponsor_expires_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) DEFAULT 'ACTIVE',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Pedidos (Orders)
CREATE TABLE IF NOT EXISTS orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id UUID REFERENCES users(id) ON DELETE SET NULL,
    customer_name VARCHAR(255) NOT NULL,
    customer_email VARCHAR(255) NOT NULL,
    shipping_address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL DEFAULT 'Bogotá D.C.',
    total_amount DECIMAL(12, 2) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'Pendiente', 
    -- Pendiente, En Banda de Picking, Facturado, Despachado, Entregado
    tracking_number VARCHAR(100),
    carrier VARCHAR(100), -- Servientrega, Coordinadora, 99minutos, Mensajeros Urbanos
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Ítems del Pedido (Order Items)
CREATE TABLE IF NOT EXISTS order_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    product_mongo_id VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    product_image VARCHAR(500),
    size VARCHAR(20) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    unit_price DECIMAL(12, 2) NOT NULL,
    total_price DECIMAL(12, 2) NOT NULL
);

-- Tabla de Transacciones y Pagos (Wompi)
CREATE TABLE IF NOT EXISTS payments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    wompi_transaction_id VARCHAR(255) UNIQUE,
    payment_method VARCHAR(50) NOT NULL, -- PSE, NEQUI, DAVIPLATA, CARD, BANCOLOMBIA
    amount_in_cents BIGINT NOT NULL,
    currency VARCHAR(10) DEFAULT 'COP',
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING', -- PENDING, APPROVED, DECLINED, VOIDED
    wompi_reference VARCHAR(255) UNIQUE NOT NULL,
    signature VARCHAR(255),
    raw_response JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Guías y Envíos (Shipments)
CREATE TABLE IF NOT EXISTS shipments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    carrier VARCHAR(100) NOT NULL,
    tracking_code VARCHAR(100) UNIQUE NOT NULL,
    custody_model VARCHAR(50) DEFAULT 'Full-Custody', -- Full-Custody, Half-Custody
    status VARCHAR(100) DEFAULT 'Generado',
    estimated_delivery DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Tarifas Logísticas de Operadores (Carrier Rates)
CREATE TABLE IF NOT EXISTS carrier_rates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    carrier_name VARCHAR(100) UNIQUE NOT NULL,
    carrier_type VARCHAR(100) NOT NULL,
    base_fee_cop DECIMAL(12, 2) NOT NULL,
    price_per_kg_cop DECIMAL(12, 2) NOT NULL,
    estimated_days INT NOT NULL,
    coverage VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'ACTIVE',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Jornadas Laborales y Costo-Minuto (Workshift Logs)
CREATE TABLE IF NOT EXISTS workshift_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workshop_id UUID REFERENCES workshops(id) ON DELETE CASCADE NOT NULL,
    operator_id VARCHAR(100) NOT NULL,
    shift_hours FLOAT DEFAULT 8.0,
    cost_per_minute_cop DECIMAL(10, 2) DEFAULT 450.0,
    total_labor_cost_cop DECIMAL(12, 2) NOT NULL,
    units_completed INT DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Métricas de Sostenibilidad Socioambiental (ESG Metrics)
CREATE TABLE IF NOT EXISTS esg_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workshop_id UUID REFERENCES workshops(id) ON DELETE CASCADE NOT NULL,
    energy_kwh FLOAT DEFAULT 120.5,
    water_usage_liters FLOAT DEFAULT 450.0,
    fair_wage_certified BOOLEAN DEFAULT TRUE,
    recycled_fabric_percent FLOAT DEFAULT 35.0,
    overall_esg_score FLOAT DEFAULT 95.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Índices Compuestos de Alto Rendimiento para PostgreSQL
CREATE INDEX IF NOT EXISTS idx_orders_customer_status ON orders(customer_email, status);
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_payments_wompi_ref ON payments(wompi_reference);
CREATE INDEX IF NOT EXISTS idx_payments_order_id ON payments(order_id);
CREATE INDEX IF NOT EXISTS idx_workshops_nit_status ON workshops(nit, status);
CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_carrier_rates_status ON carrier_rates(status);

-- ============================================================
-- STORED PROCEDURES DE SEMBRADO (SEEDING)
-- ============================================================

CREATE OR REPLACE FUNCTION sp_seed_initial_workshops(p_workshops_json JSONB)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_w JSONB;
    v_nit VARCHAR(50);
    v_clean_email VARCHAR(255);
    v_count INT := 0;
BEGIN
    FOR v_w IN SELECT * FROM jsonb_array_elements(p_workshops_json)
    LOOP
        v_nit := TRIM(v_w->>'nit');
        v_clean_email := LOWER(TRIM(v_w->>'email'));

        INSERT INTO workshops (
            id, nit, razon_social, brand_name, brand_logo, slogan,
            direccion, telefono, email, city, department,
            installed_capacity_units, quality_score, esg_score,
            is_sponsored, sponsor_priority, sponsor_tier, status
        ) VALUES (
            uuid_generate_v4(), v_nit, v_w->>'razon_social', v_w->>'brand_name',
            v_w->>'brand_logo', v_w->>'slogan', v_w->>'direccion', v_w->>'telefono',
            v_clean_email, COALESCE(v_w->>'city', 'Medellín'), COALESCE(v_w->>'department', 'Antioquia'),
            COALESCE((v_w->>'installed_capacity_units')::INT, 5000),
            COALESCE((v_w->>'quality_score')::FLOAT, 4.8),
            COALESCE((v_w->>'esg_score')::FLOAT, 95.0),
            COALESCE((v_w->>'is_sponsored')::BOOLEAN, false),
            COALESCE((v_w->>'sponsor_priority')::INT, 0),
            COALESCE(v_w->>'sponsor_tier', 'FREE'),
            COALESCE(v_w->>'status', 'ACTIVE')
        )
        ON CONFLICT (nit) DO UPDATE SET
            brand_logo = EXCLUDED.brand_logo,
            slogan = EXCLUDED.slogan,
            is_sponsored = EXCLUDED.is_sponsored,
            sponsor_priority = EXCLUDED.sponsor_priority,
            sponsor_tier = EXCLUDED.sponsor_tier;

        v_count := v_count + 1;
    END LOOP;

    RETURN jsonb_build_object('success', true, 'seededCount', v_count);
END;
$$;


CREATE OR REPLACE FUNCTION sp_seed_carrier_rates(p_rates_json JSONB)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_r JSONB;
    v_count INT := 0;
BEGIN
    FOR v_r IN SELECT * FROM jsonb_array_elements(p_rates_json)
    LOOP
        INSERT INTO carrier_rates (
            id, carrier_name, carrier_type, base_fee_cop,
            price_per_kg_cop, estimated_days, coverage, status
        ) VALUES (
            uuid_generate_v4(), v_r->>'carrier_name', v_r->>'carrier_type',
            (v_r->>'base_fee_cop')::NUMERIC(12,2), (v_r->>'price_per_kg_cop')::NUMERIC(12,2),
            (v_r->>'estimated_days')::INT, v_r->>'coverage', 'ACTIVE'
        )
        ON CONFLICT (carrier_name) DO NOTHING;

        v_count := v_count + 1;
    END LOOP;

    RETURN jsonb_build_object('success', true, 'seededCount', v_count);
END;
$$;
