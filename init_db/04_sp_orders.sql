-- ============================================================
-- MÓDULO 04: STORED PROCEDURES PARA PEDIDOS Y ORDENES COMPUESTAS
-- ============================================================

-- 1. Crear Orden Compuesta (Inserta Orden e Ítems en transacción atómica)
CREATE OR REPLACE FUNCTION sp_order_create(
    p_customer_email VARCHAR(255),
    p_customer_name VARCHAR(255),
    p_shipping_address TEXT,
    p_city VARCHAR(100),
    p_carrier VARCHAR(100),
    p_total_amount NUMERIC(12, 2),
    p_items_json JSONB
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean_email VARCHAR(255);
    v_customer_id UUID;
    v_order_id UUID;
    v_tracking_number VARCHAR(100);
    v_item JSONB;
    v_now TIMESTAMP WITH TIME ZONE;
BEGIN
    v_clean_email := LOWER(TRIM(p_customer_email));
    v_now := CURRENT_TIMESTAMP;

    -- Buscar cliente si existe en la tabla de usuarios
    SELECT id INTO v_customer_id FROM users WHERE LOWER(email) = v_clean_email LIMIT 1;

    v_order_id := uuid_generate_v4();
    v_tracking_number := 'COL-' || UPPER(SUBSTRING(REPLACE(v_order_id::text, '-', '') FROM 1 FOR 8));

    -- Insertar Cabecera del Pedido
    INSERT INTO orders (
        id, customer_id, customer_name, customer_email, shipping_address,
        city, total_amount, status, tracking_number, carrier, created_at, updated_at
    ) VALUES (
        v_order_id, v_customer_id, p_customer_name, v_clean_email, p_shipping_address,
        COALESCE(p_city, 'Bogotá D.C.'), p_total_amount, 'Pendiente', v_tracking_number,
        COALESCE(p_carrier, 'Servientrega'), v_now, v_now
    );

    -- Insertar todos los Ítems en el bucle
    FOR v_item IN SELECT * FROM jsonb_array_elements(p_items_json)
    LOOP
        INSERT INTO order_items (
            id, order_id, product_mongo_id, product_name,
            product_image, size, quantity, unit_price, total_price
        ) VALUES (
            uuid_generate_v4(), v_order_id,
            v_item->>'productId', v_item->>'description',
            COALESCE(v_item->>'image', ''), v_item->>'size',
            (v_item->>'quantity')::INT, (v_item->>'price')::NUMERIC(12, 2),
            ((v_item->>'price')::NUMERIC(12, 2) * (v_item->>'quantity')::INT)
        );
    END LOOP;

    RETURN jsonb_build_object(
        'success', true,
        'orderId', v_order_id,
        'trackingNumber', v_tracking_number,
        'status', 'Pendiente',
        'totalAmount', p_total_amount
    );
END;
$$;


-- 2. Obtener Detalle Completo de una Orden por ID (con Ítems agregados)
CREATE OR REPLACE FUNCTION sp_order_get_by_id(p_order_id VARCHAR(255))
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_uuid UUID;
    v_order RECORD;
    v_items JSONB;
BEGIN
    BEGIN
        v_uuid := p_order_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        RETURN jsonb_build_object('success', false, 'message', 'ID de pedido inválido');
    END;

    SELECT * INTO v_order FROM orders WHERE id = v_uuid LIMIT 1;

    IF v_order.id IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Pedido no encontrado');
    END IF;

    SELECT COALESCE(jsonb_agg(
        jsonb_build_object(
            'productId', i.product_mongo_id,
            'description', i.product_name,
            'image', i.product_image,
            'size', i.size,
            'quantity', i.quantity,
            'price', i.unit_price
        )
    ), '[]'::jsonb) INTO v_items
    FROM order_items i
    WHERE i.order_id = v_uuid;

    RETURN jsonb_build_object(
        'success', true,
        'order', jsonb_build_object(
            'id', v_order.id,
            'customerName', v_order.customer_name,
            'customerEmail', v_order.customer_email,
            'shippingAddress', v_order.shipping_address,
            'total', v_order.total_amount,
            'status', v_order.status,
            'trackingNumber', v_order.tracking_number,
            'carrier', v_order.carrier,
            'items', v_items,
            'createdAt', to_char(v_order.created_at, 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
            'date', to_char(v_order.created_at, 'YYYY-MM-DD')
        )
    );
END;
$$;


-- 3. Listar Todas las Órdenes (con Ítems Agregados en JSON)
CREATE OR REPLACE FUNCTION sp_order_list_all()
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_result JSONB;
BEGIN
    SELECT COALESCE(jsonb_agg(
        jsonb_build_object(
            'id', o.id,
            'customerName', o.customer_name,
            'customerEmail', o.customer_email,
            'shippingAddress', o.shipping_address,
            'total', o.total_amount,
            'status', o.status,
            'trackingNumber', o.tracking_number,
            'carrier', o.carrier,
            'items', (
                SELECT COALESCE(jsonb_agg(
                    jsonb_build_object(
                        'productId', i.product_mongo_id,
                        'description', i.product_name,
                        'image', i.product_image,
                        'size', i.size,
                        'quantity', i.quantity,
                        'price', i.unit_price
                    )
                ), '[]'::jsonb)
                FROM order_items i WHERE i.order_id = o.id
            ),
            'createdAt', to_char(o.created_at, 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
            'date', to_char(o.created_at, 'YYYY-MM-DD')
        )
    ), '[]'::jsonb) INTO v_result
    FROM orders o
    ORDER BY o.created_at DESC;

    RETURN v_result;
END;
$$;


-- 4. Listar Órdenes por Email de Cliente
CREATE OR REPLACE FUNCTION sp_order_list_by_customer(p_email VARCHAR(255))
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean_email VARCHAR(255);
    v_result JSONB;
BEGIN
    v_clean_email := LOWER(TRIM(p_email));

    SELECT COALESCE(jsonb_agg(
        jsonb_build_object(
            'id', o.id,
            'customerName', o.customer_name,
            'customerEmail', o.customer_email,
            'shippingAddress', o.shipping_address,
            'total', o.total_amount,
            'status', o.status,
            'trackingNumber', o.tracking_number,
            'carrier', o.carrier,
            'items', (
                SELECT COALESCE(jsonb_agg(
                    jsonb_build_object(
                        'productId', i.product_mongo_id,
                        'description', i.product_name,
                        'image', i.product_image,
                        'size', i.size,
                        'quantity', i.quantity,
                        'price', i.unit_price
                    )
                ), '[]'::jsonb)
                FROM order_items i WHERE i.order_id = o.id
            ),
            'createdAt', to_char(o.created_at, 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
            'date', to_char(o.created_at, 'YYYY-MM-DD')
        )
    ), '[]'::jsonb) INTO v_result
    FROM orders o
    WHERE LOWER(o.customer_email) = v_clean_email
    ORDER BY o.created_at DESC;

    RETURN v_result;
END;
$$;


-- 5. Actualizar Estado de una Orden
CREATE OR REPLACE FUNCTION sp_order_update_status(
    p_order_id VARCHAR(255),
    p_status VARCHAR(50)
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_uuid UUID;
BEGIN
    BEGIN
        v_uuid := p_order_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        RETURN jsonb_build_object('success', false, 'message', 'ID de pedido inválido');
    END;

    UPDATE orders
    SET status = p_status,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = v_uuid;

    IF NOT FOUND THEN
        RETURN jsonb_build_object('success', false, 'message', 'Pedido no encontrado');
    END IF;

    RETURN sp_order_get_by_id(p_order_id);
END;
$$;
