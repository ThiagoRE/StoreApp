-- ============================================================
-- MÓDULO 03: STORED PROCEDURES PARA TALLERES Y PATROCINIOS
-- ============================================================

-- 1. Crear nuevo taller confeccionista
CREATE OR REPLACE FUNCTION sp_workshop_create(
    p_nit VARCHAR(50),
    p_razon_social VARCHAR(255),
    p_brand_name VARCHAR(255),
    p_brand_logo VARCHAR(500) DEFAULT NULL,
    p_slogan VARCHAR(255) DEFAULT NULL,
    p_direccion VARCHAR(255) DEFAULT NULL,
    p_telefono VARCHAR(50) DEFAULT NULL,
    p_email VARCHAR(255) DEFAULT NULL,
    p_password_hash VARCHAR(255) DEFAULT NULL,
    p_city VARCHAR(100) DEFAULT 'Medellín',
    p_department VARCHAR(100) DEFAULT 'Antioquia',
    p_installed_capacity INT DEFAULT 5000,
    p_is_sponsored BOOLEAN DEFAULT FALSE,
    p_sponsor_priority INT DEFAULT 0,
    p_sponsor_tier VARCHAR(50) DEFAULT 'FREE'
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean_email VARCHAR(255);
    v_clean_nit VARCHAR(50);
    v_existing_id UUID;
    v_new_id UUID;
    v_record RECORD;
BEGIN
    v_clean_email := LOWER(TRIM(p_email));
    v_clean_nit := TRIM(p_nit);

    -- Verificar colisión por NIT o Email
    SELECT id INTO v_existing_id 
    FROM workshops 
    WHERE nit = v_clean_nit OR LOWER(email) = v_clean_email 
    LIMIT 1;

    IF v_existing_id IS NOT NULL THEN
        RETURN jsonb_build_object(
            'success', false,
            'message', 'El taller con este NIT o correo ya se encuentra registrado'
        );
    END IF;

    v_new_id := uuid_generate_v4();

    INSERT INTO workshops (
        id, nit, razon_social, brand_name, brand_logo, slogan, direccion,
        telefono, email, password_hash, city, department, installed_capacity_units,
        is_sponsored, sponsor_priority, sponsor_tier, status, created_at
    ) VALUES (
        v_new_id, v_clean_nit, p_razon_social, p_brand_name, p_brand_logo,
        COALESCE(p_slogan, 'Taller Afiliado C2M'), COALESCE(p_direccion, ''),
        COALESCE(p_telefono, ''), v_clean_email, p_password_hash,
        COALESCE(p_city, 'Medellín'), COALESCE(p_department, 'Antioquia'),
        COALESCE(p_installed_capacity, 5000), p_is_sponsored, p_sponsor_priority,
        p_sponsor_tier, 'ACTIVE', CURRENT_TIMESTAMP
    );

    SELECT * INTO v_record FROM workshops WHERE id = v_new_id;

    RETURN jsonb_build_object(
        'success', true,
        'message', 'Registro de tienda exitoso.',
        'workshopId', v_new_id,
        'nit', v_clean_nit,
        'brandName', p_brand_name,
        'token', 'C2M-STORE-TOKEN-' || UPPER(SUBSTRING(REPLACE(v_new_id::text, '-', '') FROM 1 FOR 12)),
        'store', jsonb_build_object(
            'id', v_record.id,
            'nit', v_record.nit,
            'razonSocial', v_record.razon_social,
            'brandName', v_record.brand_name,
            'brandLogo', v_record.brand_logo,
            'slogan', v_record.slogan,
            'direccion', v_record.direccion,
            'telefono', v_record.telefono,
            'email', v_record.email,
            'city', v_record.city,
            'department', v_record.department,
            'qualityScore', COALESCE(v_record.quality_score, 4.8),
            'esgScore', COALESCE(v_record.esg_score, 95.0),
            'installedCapacity', COALESCE(v_record.installed_capacity_units, 5000),
            'isSponsored', COALESCE(v_record.is_sponsored, false),
            'sponsorPriority', COALESCE(v_record.sponsor_priority, 0),
            'sponsorTier', COALESCE(v_record.sponsor_tier, 'FREE'),
            'status', v_record.status,
            'categories', jsonb_build_array('Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología')
        )
    );
END;
$$;


-- 2. Listar talleres patrocinados activos
CREATE OR REPLACE FUNCTION sp_workshop_list_sponsored()
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_result JSONB;
BEGIN
    SELECT COALESCE(jsonb_agg(
        jsonb_build_object(
            'id', w.id,
            'nit', w.nit,
            'razonSocial', w.razon_social,
            'brandName', w.brand_name,
            'brandLogo', w.brand_logo,
            'slogan', COALESCE(w.slogan, 'Taller Afiliado C2M'),
            'direccion', w.direccion,
            'telefono', w.telefono,
            'email', w.email,
            'city', w.city,
            'department', w.department,
            'qualityScore', COALESCE(w.quality_score, 4.8),
            'esgScore', COALESCE(w.esg_score, 95.0),
            'installedCapacity', COALESCE(w.installed_capacity_units, 5000),
            'isSponsored', COALESCE(w.is_sponsored, false),
            'sponsorPriority', COALESCE(w.sponsor_priority, 0),
            'sponsorTier', COALESCE(w.sponsor_tier, 'FREE'),
            'status', w.status,
            'categories', jsonb_build_array('Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología')
        )
    ), '[]'::jsonb) INTO v_result
    FROM workshops w
    WHERE w.is_sponsored = TRUE AND w.status = 'ACTIVE'
    ORDER BY w.sponsor_priority DESC, w.quality_score DESC;

    RETURN v_result;
END;
$$;


-- 3. Listar todos los talleres priorizando patrocinados
CREATE OR REPLACE FUNCTION sp_workshop_list_all()
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_result JSONB;
BEGIN
    SELECT COALESCE(jsonb_agg(
        jsonb_build_object(
            'id', w.id,
            'nit', w.nit,
            'razonSocial', w.razon_social,
            'brandName', w.brand_name,
            'brandLogo', w.brand_logo,
            'slogan', COALESCE(w.slogan, 'Taller Afiliado C2M'),
            'direccion', w.direccion,
            'telefono', w.telefono,
            'email', w.email,
            'city', w.city,
            'department', w.department,
            'qualityScore', COALESCE(w.quality_score, 4.8),
            'esgScore', COALESCE(w.esg_score, 95.0),
            'installedCapacity', COALESCE(w.installed_capacity_units, 5000),
            'isSponsored', COALESCE(w.is_sponsored, false),
            'sponsorPriority', COALESCE(w.sponsor_priority, 0),
            'sponsorTier', COALESCE(w.sponsor_tier, 'FREE'),
            'status', w.status,
            'categories', jsonb_build_array('Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología')
        )
    ), '[]'::jsonb) INTO v_result
    FROM workshops w
    ORDER BY w.is_sponsored DESC, w.sponsor_priority DESC;

    RETURN v_result;
END;
$$;


-- 4. Búsqueda polimórfica de taller por UUID, NIT o Nombre de marca
CREATE OR REPLACE FUNCTION sp_workshop_get_by_id_or_nit_or_brand(p_search VARCHAR(255))
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_record RECORD;
    v_uuid UUID;
BEGIN
    BEGIN
        v_uuid := p_search::UUID;
    EXCEPTION WHEN OTHERS THEN
        v_uuid := NULL;
    END;

    IF v_uuid IS NOT NULL THEN
        SELECT * INTO v_record FROM workshops WHERE id = v_uuid LIMIT 1;
    ELSE
        SELECT * INTO v_record FROM workshops 
        WHERE nit = TRIM(p_search) 
           OR brand_name ILIKE '%' || TRIM(p_search) || '%'
           OR LOWER(email) = LOWER(TRIM(p_search))
        LIMIT 1;
    END IF;

    IF v_record.id IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Tienda no encontrada');
    END IF;

    RETURN jsonb_build_object(
        'success', true,
        'store', jsonb_build_object(
            'id', v_record.id,
            'nit', v_record.nit,
            'razonSocial', v_record.razon_social,
            'brandName', v_record.brand_name,
            'brandLogo', v_record.brand_logo,
            'slogan', COALESCE(v_record.slogan, 'Taller Afiliado C2M'),
            'direccion', v_record.direccion,
            'telefono', v_record.telefono,
            'email', v_record.email,
            'city', v_record.city,
            'department', v_record.department,
            'qualityScore', COALESCE(v_record.quality_score, 4.8),
            'esgScore', COALESCE(v_record.esg_score, 95.0),
            'installedCapacity', COALESCE(v_record.installed_capacity_units, 5000),
            'isSponsored', COALESCE(v_record.is_sponsored, false),
            'sponsorPriority', COALESCE(v_record.sponsor_priority, 0),
            'sponsorTier', COALESCE(v_record.sponsor_tier, 'FREE'),
            'status', v_record.status,
            'categories', jsonb_build_array('Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología')
        )
    );
END;
$$;


-- 5. Actualizar patrocinio de taller
CREATE OR REPLACE FUNCTION sp_workshop_update_sponsor(
    p_workshop_id VARCHAR(255),
    p_is_sponsored BOOLEAN,
    p_sponsor_priority INT,
    p_sponsor_tier VARCHAR(50)
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_uuid UUID;
    v_record RECORD;
BEGIN
    BEGIN
        v_uuid := p_workshop_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        SELECT id INTO v_uuid FROM workshops WHERE nit = TRIM(p_workshop_id) LIMIT 1;
    END;

    IF v_uuid IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Tienda no encontrada');
    END IF;

    UPDATE workshops
    SET is_sponsored = p_is_sponsored,
        sponsor_priority = p_sponsor_priority,
        sponsor_tier = p_sponsor_tier
    WHERE id = v_uuid;

    SELECT * INTO v_record FROM workshops WHERE id = v_uuid;

    RETURN jsonb_build_object(
        'success', true,
        'message', 'Estado de patrocinio de ' || v_record.brand_name || ' actualizado correctamente.',
        'store', jsonb_build_object(
            'id', v_record.id,
            'nit', v_record.nit,
            'razonSocial', v_record.razon_social,
            'brandName', v_record.brand_name,
            'brandLogo', v_record.brand_logo,
            'slogan', COALESCE(v_record.slogan, 'Taller Afiliado C2M'),
            'direccion', v_record.direccion,
            'telefono', v_record.telefono,
            'email', v_record.email,
            'city', v_record.city,
            'department', v_record.department,
            'qualityScore', COALESCE(v_record.quality_score, 4.8),
            'esgScore', COALESCE(v_record.esg_score, 95.0),
            'installedCapacity', COALESCE(v_record.installed_capacity_units, 5000),
            'isSponsored', COALESCE(v_record.is_sponsored, false),
            'sponsorPriority', COALESCE(v_record.sponsor_priority, 0),
            'sponsorTier', COALESCE(v_record.sponsor_tier, 'FREE'),
            'status', v_record.status,
            'categories', jsonb_build_array('Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología')
        )
    );
END;
$$;


-- 6. Actualizar perfil de taller
CREATE OR REPLACE FUNCTION sp_workshop_update_profile(
    p_workshop_id VARCHAR(255),
    p_nit VARCHAR(50) DEFAULT NULL,
    p_razon_social VARCHAR(255) DEFAULT NULL,
    p_brand_name VARCHAR(255) DEFAULT NULL,
    p_brand_logo VARCHAR(500) DEFAULT NULL,
    p_slogan VARCHAR(255) DEFAULT NULL,
    p_direccion VARCHAR(255) DEFAULT NULL,
    p_telefono VARCHAR(50) DEFAULT NULL,
    p_email VARCHAR(255) DEFAULT NULL,
    p_city VARCHAR(100) DEFAULT NULL,
    p_department VARCHAR(100) DEFAULT NULL,
    p_installed_capacity INT DEFAULT NULL
)
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_uuid UUID;
    v_existing_conflict UUID;
    v_clean_email VARCHAR(255);
    v_clean_nit VARCHAR(50);
    v_record RECORD;
BEGIN
    BEGIN
        v_uuid := p_workshop_id::UUID;
    EXCEPTION WHEN OTHERS THEN
        SELECT id INTO v_uuid FROM workshops 
        WHERE nit = TRIM(p_workshop_id) OR LOWER(email) = LOWER(TRIM(p_workshop_id)) 
        LIMIT 1;
    END;

    IF v_uuid IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Tienda o taller no encontrado');
    END IF;

    -- Validar colisión de Email si cambia
    IF p_email IS NOT NULL THEN
        v_clean_email := LOWER(TRIM(p_email));
        SELECT id INTO v_existing_conflict FROM workshops 
        WHERE LOWER(email) = v_clean_email AND id != v_uuid LIMIT 1;

        IF v_existing_conflict IS NOT NULL THEN
            RETURN jsonb_build_object('success', false, 'message', 'El correo electrónico ya pertenece a otra tienda registrada');
        END IF;
    END IF;

    -- Validar colisión de NIT si cambia
    IF p_nit IS NOT NULL THEN
        v_clean_nit := TRIM(p_nit);
        SELECT id INTO v_existing_conflict FROM workshops 
        WHERE nit = v_clean_nit AND id != v_uuid LIMIT 1;

        IF v_existing_conflict IS NOT NULL THEN
            RETURN jsonb_build_object('success', false, 'message', 'El NIT ya pertenece a otra tienda registrada');
        END IF;
    END IF;

    UPDATE workshops
    SET nit = COALESCE(v_clean_nit, nit),
        email = COALESCE(v_clean_email, email),
        razon_social = COALESCE(p_razon_social, razon_social),
        brand_name = COALESCE(p_brand_name, brand_name),
        brand_logo = COALESCE(p_brand_logo, brand_logo),
        slogan = COALESCE(p_slogan, slogan),
        direccion = COALESCE(p_direccion, direccion),
        telefono = COALESCE(p_telefono, telefono),
        city = COALESCE(p_city, city),
        department = COALESCE(p_department, department),
        installed_capacity_units = COALESCE(p_installed_capacity, installed_capacity_units)
    WHERE id = v_uuid;

    SELECT * INTO v_record FROM workshops WHERE id = v_uuid;

    RETURN jsonb_build_object(
        'success', true,
        'message', 'Perfil de la tienda actualizado correctamente.',
        'store', jsonb_build_object(
            'id', v_record.id,
            'nit', v_record.nit,
            'razonSocial', v_record.razon_social,
            'brandName', v_record.brand_name,
            'brandLogo', v_record.brand_logo,
            'slogan', COALESCE(v_record.slogan, 'Taller Afiliado C2M'),
            'direccion', v_record.direccion,
            'telefono', v_record.telefono,
            'email', v_record.email,
            'city', v_record.city,
            'department', v_record.department,
            'qualityScore', COALESCE(v_record.quality_score, 4.8),
            'esgScore', COALESCE(v_record.esg_score, 95.0),
            'installedCapacity', COALESCE(v_record.installed_capacity_units, 5000),
            'isSponsored', COALESCE(v_record.is_sponsored, false),
            'sponsorPriority', COALESCE(v_record.sponsor_priority, 0),
            'sponsorTier', COALESCE(v_record.sponsor_tier, 'FREE'),
            'status', v_record.status,
            'categories', jsonb_build_array('Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología')
        )
    );
END;
$$;


-- 7. Autenticación de taller por NIT o Email
CREATE OR REPLACE FUNCTION sp_workshop_login(p_identifier VARCHAR(255))
RETURNS JSONB
LANGUAGE plpgsql
AS $$
DECLARE
    v_clean VARCHAR(255);
    v_record RECORD;
BEGIN
    v_clean := LOWER(TRIM(p_identifier));

    SELECT * INTO v_record FROM workshops 
    WHERE nit = TRIM(p_identifier) OR LOWER(email) = v_clean 
    LIMIT 1;

    IF v_record.id IS NULL THEN
        RETURN jsonb_build_object('success', false, 'message', 'Tienda o taller no encontrado con los datos ingresados');
    END IF;

    RETURN jsonb_build_object(
        'success', true,
        'id', v_record.id,
        'nit', v_record.nit,
        'brandName', v_record.brand_name,
        'passwordHash', v_record.password_hash,
        'token', 'C2M-STORE-TOKEN-' || UPPER(SUBSTRING(REPLACE(v_record.id::text, '-', '') FROM 1 FOR 12)),
        'store', jsonb_build_object(
            'id', v_record.id,
            'nit', v_record.nit,
            'razonSocial', v_record.razon_social,
            'brandName', v_record.brand_name,
            'brandLogo', v_record.brand_logo,
            'slogan', COALESCE(v_record.slogan, 'Taller Afiliado C2M'),
            'direccion', v_record.direccion,
            'telefono', v_record.telefono,
            'email', v_record.email,
            'city', v_record.city,
            'department', v_record.department,
            'qualityScore', COALESCE(v_record.quality_score, 4.8),
            'esgScore', COALESCE(v_record.esg_score, 95.0),
            'installedCapacity', COALESCE(v_record.installed_capacity_units, 5000),
            'isSponsored', COALESCE(v_record.is_sponsored, false),
            'sponsorPriority', COALESCE(v_record.sponsor_priority, 0),
            'sponsorTier', COALESCE(v_record.sponsor_tier, 'FREE'),
            'status', v_record.status,
            'categories', jsonb_build_array('Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología')
        )
    );
END;
$$;
