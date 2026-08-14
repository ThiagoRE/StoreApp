-- ============================================================
-- MÓDULO 05: STORED PROCEDURES PARA PAGOS Wompi, Nequi Y Webhooks
-- ============================================================

-- 1. Inicializar Transacción de Pago Wompi
CREATE OR REPLACE FUNCTION sp_payment_initiate(
    p_order_id VARCHAR(255),
    p_payment_method VARCHAR(50),
    p_amount_in_cents BIGINT,
    p_currency VARCHAR(10),
    p_reference VARCHAR(255),
    p_signature VARCHAR(255)
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_order_uuid UUID;
    v_payment_id UUID;
BEGIN
    BEGIN
        v_order_uuid := p_order_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        RETURN jsonb_build_object('success', false, 'message', 'ID de pedido inválido');
    END;

    IF NOT EXISTS (SELECT 1 FROM orders WHERE id = v_order_uuid) THEN
        RETURN jsonb_build_object('success', false, 'message', 'Pedido no encontrado');
    END IF;

    v_payment_id := uuid_generate_v4();

    INSERT INTO payments (
        id, order_id, payment_method, amount_in_cents, currency,
        status, wompi_reference, signature, created_at, updated_at
    ) VALUES (
        v_payment_id, v_order_uuid, p_payment_method, p_amount_in_cents, COALESCE(p_currency, 'COP'),
        'PENDING', p_reference, p_signature, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
    );

    RETURN jsonb_build_object(
        'success', true,
        'paymentId', v_payment_id,
        'reference', p_reference,
        'signature', p_signature,
        'currency', COALESCE(p_currency, 'COP'),
        'amountInCents', p_amount_in_cents
    );
END;
$$;


-- 2. Registrar Pago Push Nequi
CREATE OR REPLACE FUNCTION sp_payment_create_nequi(
    p_order_id VARCHAR(255),
    p_amount_in_cents BIGINT,
    p_reference VARCHAR(255),
    p_transaction_id VARCHAR(255),
    p_signature VARCHAR(255)
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_order_uuid UUID;
    v_payment_id UUID;
BEGIN
    BEGIN
        v_order_uuid := p_order_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        RETURN jsonb_build_object('success', false, 'message', 'ID de pedido inválido');
    END;

    IF NOT EXISTS (SELECT 1 FROM orders WHERE id = v_order_uuid) THEN
        RETURN jsonb_build_object('success', false, 'message', 'Pedido no encontrado');
    END IF;

    v_payment_id := uuid_generate_v4();

    INSERT INTO payments (
        id, order_id, payment_method, amount_in_cents, currency,
        status, wompi_reference, wompi_transaction_id, signature, created_at, updated_at
    ) VALUES (
        v_payment_id, v_order_uuid, 'NEQUI_PUSH', p_amount_in_cents, 'COP',
        'PENDING', p_reference, p_transaction_id, p_signature, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
    );

    RETURN jsonb_build_object(
        'success', true,
        'paymentId', v_payment_id,
        'reference', p_reference
    );
END;
$$;


-- 3. Procesar Pago Daviplata OTP (Inserta Pago APPROVED y actualiza Order status = 'Facturado' en una sola transacción)
CREATE OR REPLACE FUNCTION sp_payment_process_daviplata(
    p_order_id VARCHAR(255),
    p_amount_in_cents BIGINT,
    p_reference VARCHAR(255),
    p_transaction_id VARCHAR(255),
    p_signature VARCHAR(255)
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_order_uuid UUID;
    v_payment_id UUID;
BEGIN
    BEGIN
        v_order_uuid := p_order_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        RETURN jsonb_build_object('success', false, 'message', 'ID de pedido inválido');
    END;

    IF NOT EXISTS (SELECT 1 FROM orders WHERE id = v_order_uuid) THEN
        RETURN jsonb_build_object('success', false, 'message', 'Pedido no encontrado');
    END IF;

    v_payment_id := uuid_generate_v4();

    -- Inserta registro de pago aprobado
    INSERT INTO payments (
        id, order_id, payment_method, amount_in_cents, currency,
        status, wompi_reference, wompi_transaction_id, signature, created_at, updated_at
    ) VALUES (
        v_payment_id, v_order_uuid, 'DAVIPLATA_OTP', p_amount_in_cents, 'COP',
        'APPROVED', p_reference, p_transaction_id, p_signature, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
    );

    -- Actualiza el estado del pedido automáticamente a Facturado
    UPDATE orders 
    SET status = 'Facturado', updated_at = CURRENT_TIMESTAMP 
    WHERE id = v_order_uuid;

    RETURN jsonb_build_object(
        'success', true,
        'paymentId', v_payment_id,
        'reference', p_reference
    );
END;
$$;


-- 4. Procesar Webhook Asíncrono de Wompi (Actualiza transacción y ajusta estado de la orden de forma orquestada)
CREATE OR REPLACE FUNCTION sp_payment_process_wompi_webhook(
    p_reference VARCHAR(255),
    p_status VARCHAR(50),
    p_transaction_id VARCHAR(255),
    p_raw_response JSONB
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_payment_id UUID;
    v_order_id UUID;
    v_new_order_status VARCHAR(50);
BEGIN
    SELECT id, order_id INTO v_payment_id, v_order_id
    FROM payments
    WHERE wompi_reference = p_reference
    LIMIT 1;

    IF v_payment_id IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Referencia de pago no encontrada');
    END IF;

    -- Lógica de orquestación de estado de pedido
    IF p_status = 'APPROVED' THEN
        v_new_order_status := 'Facturado';
    ELSIF p_status IN ('DECLINED', 'VOIDED', 'ERROR') THEN
        v_new_order_status := 'Novedad en Pago';
    ELSE
        v_new_order_status := NULL;
    END IF;

    -- Actualizar pago
    UPDATE payments
    SET status = p_status,
        wompi_transaction_id = p_transaction_id,
        raw_response = p_raw_response,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = v_payment_id;

    -- Actualizar pedido vinculado
    IF v_new_order_status IS NOT NULL THEN
        UPDATE orders
        SET status = v_new_order_status,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = v_order_id;
    END IF;

    RETURN jsonb_build_object(
        'success', true,
        'paymentId', v_payment_id,
        'orderId', v_order_id,
        'orderStatus', v_new_order_status
    );
END;
$$;
