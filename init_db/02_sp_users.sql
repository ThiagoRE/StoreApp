-- ============================================================
-- MÓDULO 02: STORED PROCEDURES PARA USUARIOS Y AUTENTICACIÓN
-- ============================================================

-- 1. Registro de nuevo usuario (Verifica email único y crea registro atómico)
CREATE OR REPLACE FUNCTION sp_user_register(
    p_email VARCHAR(255),
    p_password_hash VARCHAR(255),
    p_full_name VARCHAR(255),
    p_doc_type VARCHAR(20),
    p_doc_number VARCHAR(50),
    p_phone VARCHAR(50),
    p_addresses_json JSONB DEFAULT '[]'::jsonb,
    p_habeas_data_accepted BOOLEAN DEFAULT TRUE,
    p_habeas_data_ip VARCHAR(100) DEFAULT NULL
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean_email VARCHAR(255);
    v_existing_id UUID;
    v_new_id UUID;
    v_now TIMESTAMP WITH TIME ZONE;
    v_user_json JSONB;
BEGIN
    v_clean_email := LOWER(TRIM(p_email));
    v_now := CURRENT_TIMESTAMP;

    -- Verificar si ya existe un usuario con este correo
    SELECT id INTO v_existing_id FROM users WHERE LOWER(email) = v_clean_email LIMIT 1;
    IF v_existing_id IS NOT NULL THEN
        RETURN jsonb_build_object(
            'success', false,
            'message', 'El correo electrónico ya se encuentra registrado. Por favor inicia sesión.'
        );
    END IF;

    v_new_id := uuid_generate_v4();

    INSERT INTO users (
        id, email, password_hash, full_name, doc_type, doc_number, phone,
        role, habeas_data_accepted, habeas_data_accepted_at, habeas_data_ip,
        addresses, created_at, updated_at
    ) VALUES (
        v_new_id, v_clean_email, p_password_hash, p_full_name,
        COALESCE(p_doc_type, 'CC'), p_doc_number, p_phone,
        'CUSTOMER', p_habeas_data_accepted, v_now, p_habeas_data_ip,
        p_addresses_json, v_now, v_now
    );

    SELECT jsonb_build_object(
        'id', v_new_id,
        'name', p_full_name,
        'email', v_clean_email,
        'docType', COALESCE(p_doc_type, 'CC'),
        'docNumber', p_doc_number,
        'phone', p_phone,
        'role', 'CUSTOMER',
        'addresses', p_addresses_json,
        'habeasDataAccepted', p_habeas_data_accepted,
        'createdAt', to_char(v_now, 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')
    ) INTO v_user_json;

    RETURN jsonb_build_object(
        'success', true,
        'message', 'Usuario registrado exitosamente.',
        'user', v_user_json,
        'token', 'C2M-TOKEN-' || UPPER(SUBSTRING(REPLACE(v_new_id::text, '-', '') FROM 1 FOR 12))
    );
END;
$$;


-- 2. Autenticación de usuario por email
CREATE OR REPLACE FUNCTION sp_user_get_by_email(p_email VARCHAR(255))
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean_email VARCHAR(255);
    v_record RECORD;
BEGIN
    v_clean_email := LOWER(TRIM(p_email));
    
    SELECT * INTO v_record FROM users WHERE LOWER(email) = v_clean_email LIMIT 1;
    
    IF v_record.id IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Credenciales inválidas. Usuario no registrado.');
    END IF;

    RETURN jsonb_build_object(
        'success', true,
        'id', v_record.id,
        'email', v_record.email,
        'passwordHash', v_record.password_hash,
        'name', v_record.full_name,
        'docType', v_record.doc_type,
        'docNumber', v_record.doc_number,
        'phone', v_record.phone,
        'role', v_record.role,
        'addresses', COALESCE(v_record.addresses, '[]'::jsonb),
        'habeasDataAccepted', COALESCE(v_record.habeas_data_accepted, true),
        'createdAt', to_char(v_record.created_at, 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')
    );
END;
$$;


-- 3. Obtener perfil de usuario por email
CREATE OR REPLACE FUNCTION sp_user_get_profile(p_email VARCHAR(255))
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean_email VARCHAR(255);
    v_record RECORD;
BEGIN
    v_clean_email := LOWER(TRIM(p_email));
    
    SELECT * INTO v_record FROM users WHERE LOWER(email) = v_clean_email LIMIT 1;
    
    IF v_record.id IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Usuario no encontrado');
    END IF;

    RETURN jsonb_build_object(
        'success', true,
        'id', v_record.id,
        'name', v_record.full_name,
        'email', v_record.email,
        'docType', v_record.doc_type,
        'docNumber', v_record.doc_number,
        'phone', v_record.phone,
        'role', v_record.role,
        'addresses', COALESCE(v_record.addresses, '[]'::jsonb),
        'habeasDataAccepted', COALESCE(v_record.habeas_data_accepted, true),
        'createdAt', to_char(v_record.created_at, 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')
    );
END;
$$;


-- 4. Actualizar perfil y direcciones de usuario
CREATE OR REPLACE FUNCTION sp_user_update_profile(
    p_email VARCHAR(255),
    p_name VARCHAR(255) DEFAULT NULL,
    p_doc_type VARCHAR(20) DEFAULT NULL,
    p_doc_number VARCHAR(50) DEFAULT NULL,
    p_phone VARCHAR(50) DEFAULT NULL,
    p_addresses_json JSONB DEFAULT NULL
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean_email VARCHAR(255);
    v_user_id UUID;
    v_record RECORD;
BEGIN
    v_clean_email := LOWER(TRIM(p_email));

    SELECT id INTO v_user_id FROM users WHERE LOWER(email) = v_clean_email LIMIT 1;
    IF v_user_id IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Usuario no encontrado');
    END IF;

    UPDATE users
    SET full_name = COALESCE(p_name, full_name),
        doc_type = COALESCE(p_doc_type, doc_type),
        doc_number = COALESCE(p_doc_number, doc_number),
        phone = COALESCE(p_phone, phone),
        addresses = COALESCE(p_addresses_json, addresses),
        updated_at = CURRENT_TIMESTAMP
    WHERE id = v_user_id;

    SELECT * INTO v_record FROM users WHERE id = v_user_id;

    RETURN jsonb_build_object(
        'success', true,
        'message', 'Perfil y direcciones actualizadas exitosamente.',
        'user', jsonb_build_object(
            'id', v_record.id,
            'name', v_record.full_name,
            'email', v_record.email,
            'docType', v_record.doc_type,
            'docNumber', v_record.doc_number,
            'phone', v_record.phone,
            'role', v_record.role,
            'addresses', COALESCE(v_record.addresses, '[]'::jsonb),
            'habeasDataAccepted', COALESCE(v_record.habeas_data_accepted, true),
            'createdAt', to_char(v_record.created_at, 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')
        )
    );
END;
$$;
