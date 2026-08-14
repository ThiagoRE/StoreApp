-- ============================================================
-- MÓDULO 07: STORED PROCEDURES PARA LOGÍSTICA, SUBASTAS Y ANALYTICS
-- ============================================================

-- 1. Obtener Tarifas Logísticas Activas para Motor de Enrutamiento
CREATE OR REPLACE FUNCTION sp_logistics_get_active_carrier_rates()
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_result JSONB;
BEGIN
    SELECT COALESCE(jsonb_agg(
        jsonb_build_object(
            'id', r.id,
            'carrierName', r.carrier_name,
            'carrierType', r.carrier_type,
            'baseFeeCOP', r.base_fee_cop,
            'pricePerKgCOP', r.price_per_kg_cop,
            'estimatedDays', r.estimated_days,
            'coverage', r.coverage,
            'status', r.status
        )
    ), '[]'::jsonb) INTO v_result
    FROM carrier_rates r
    WHERE r.status = 'ACTIVE';

    RETURN v_result;
END;
$$;


-- 2. Obtener Datos de Talleres en Lote para Subasta Inversa C2M
CREATE OR REPLACE FUNCTION sp_auction_get_workshops_batch(p_workshop_ids_json JSONB)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_result JSONB;
BEGIN
    SELECT COALESCE(jsonb_agg(
        jsonb_build_object(
            'id', w.id,
            'brandName', w.brand_name,
            'qualityScore', COALESCE(w.quality_score, 4.8),
            'esgScore', COALESCE(w.esg_score, 95.0)
        )
    ), '[]'::jsonb) INTO v_result
    FROM workshops w
    WHERE w.id IN (
        SELECT (elem->>'workshopId')::UUID 
        FROM jsonb_array_elements(p_workshop_ids_json) elem
        WHERE (elem->>'workshopId') ~ '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
    );

    RETURN v_result;
END;
$$;


-- 3. Obtener Ventas Históricas por SKU para Predicción de Demanda AI (Prophet + LSTM)
CREATE OR REPLACE FUNCTION sp_analytics_get_historical_sales(p_sku_id VARCHAR(255))
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_result JSONB;
BEGIN
    SELECT COALESCE(jsonb_agg(i.quantity), '[]'::jsonb) INTO v_result
    FROM order_items i
    WHERE i.product_mongo_id = p_sku_id
    ORDER BY i.id ASC;

    RETURN v_result;
END;
$$;
