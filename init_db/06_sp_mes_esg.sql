-- ============================================================
-- MÓDULO 06: STORED PROCEDURES PARA PLANTA MES, JORNADAS Y ESG
-- ============================================================

-- 1. Obtener Rating de Calidad del Taller para Liquidación de Pagos
CREATE OR REPLACE FUNCTION sp_workshop_get_quality_score(p_workshop_id VARCHAR(255))
RETURNS NUMERIC
LANGUAGE plpgsql
AS $$
DECLARE
    v_uuid UUID;
    v_score NUMERIC;
BEGIN
    BEGIN
        v_uuid := p_workshop_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        RETURN 4.8;
    END;

    SELECT quality_score INTO v_score FROM workshops WHERE id = v_uuid LIMIT 1;
    RETURN COALESCE(v_score, 4.8);
END;
$$;


-- 2. Registrar Jornada Laboral / Costo-Minuto en MES (Workshift)
CREATE OR REPLACE FUNCTION sp_mes_register_workshift(
    p_workshop_id VARCHAR(255),
    p_operator_id VARCHAR(100),
    p_shift_hours NUMERIC(5, 2),
    p_cost_per_minute_cop NUMERIC(10, 2),
    p_total_labor_cost_cop NUMERIC(12, 2),
    p_units_completed INT
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_workshop_uuid UUID;
    v_log_id UUID;
BEGIN
    BEGIN
        v_workshop_uuid := p_workshop_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        v_workshop_uuid := NULL;
    END;

    IF v_workshop_uuid IS NOT NULL AND EXISTS (SELECT 1 FROM workshops WHERE id = v_workshop_uuid) THEN
        v_log_id := uuid_generate_v4();
        INSERT INTO workshift_logs (
            id, workshop_id, operator_id, shift_hours,
            cost_per_minute_cop, total_labor_cost_cop, units_completed, created_at
        ) VALUES (
            v_log_id, v_workshop_uuid, p_operator_id, p_shift_hours,
            p_cost_per_minute_cop, p_total_labor_cost_cop, p_units_completed, CURRENT_TIMESTAMP
        );
    END IF;

    RETURN jsonb_build_object('success', true, 'logId', v_log_id);
END;
$$;


-- 3. Registrar Auditoría ESG y Actualizar Puntaje del Taller en Vivo (Orquestación Compuesta)
CREATE OR REPLACE FUNCTION sp_mes_audit_esg(
    p_workshop_id VARCHAR(255),
    p_energy_kwh NUMERIC(10, 2),
    p_water_usage_liters NUMERIC(10, 2),
    p_fair_wage_certified BOOLEAN,
    p_recycled_fabric_percent NUMERIC(5, 2),
    p_overall_esg_score NUMERIC(5, 2)
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_workshop_uuid UUID;
    v_esg_id UUID;
BEGIN
    BEGIN
        v_workshop_uuid := p_workshop_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        v_workshop_uuid := NULL;
    END;

    IF v_workshop_uuid IS NOT NULL AND EXISTS (SELECT 1 FROM workshops WHERE id = v_workshop_uuid) THEN
        v_esg_id := uuid_generate_v4();

        -- Insertar métrica ESG
        INSERT INTO esg_metrics (
            id, workshop_id, energy_kwh, water_usage_liters,
            fair_wage_certified, recycled_fabric_percent, overall_esg_score, created_at
        ) VALUES (
            v_esg_id, v_workshop_uuid, p_energy_kwh, p_water_usage_liters,
            p_fair_wage_certified, p_recycled_fabric_percent, p_overall_esg_score, CURRENT_TIMESTAMP
        );

        -- Actualizar el puntaje ESG en vivo dentro de la tabla workshops
        UPDATE workshops
        SET esg_score = p_overall_esg_score
        WHERE id = v_workshop_uuid;
    END IF;

    RETURN jsonb_build_object(
        'success', true,
        'esgId', v_esg_id,
        'overallESGScore', p_overall_esg_score
    );
END;
$$;
