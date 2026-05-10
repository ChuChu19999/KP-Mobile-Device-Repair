-- Схема единой БД для локального клиента (этап A) и сетевого API (этап B).
-- Имя схемы должно совпадать с POSTGRES_DB_SCHEMA в backend/.env и local/.env.

CREATE SCHEMA IF NOT EXISTS mobile_device_repair;

SET search_path TO mobile_device_repair, public;

CREATE EXTENSION IF NOT EXISTS pg_trgm;

DO $$
BEGIN
    CREATE TYPE mobile_device_repair.user_role AS ENUM ('admin', 'master', 'reception');
EXCEPTION
    WHEN duplicate_object THEN NULL;
END $$;

DO $$
BEGIN
    CREATE TYPE mobile_device_repair.repair_status AS ENUM (
        'accepted',
        'in_diagnostics',
        'in_repair',
        'ready',
        'issued'
    );
EXCEPTION
    WHEN duplicate_object THEN NULL;
END $$;

CREATE TABLE IF NOT EXISTS mobile_device_repair.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(500) NOT NULL,
    role mobile_device_repair.user_role NOT NULL DEFAULT 'reception',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_users_email UNIQUE (email)
);

CREATE TABLE IF NOT EXISTS mobile_device_repair.clients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(500) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    email VARCHAR(255),
    note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_clients_phone_trgm
    ON mobile_device_repair.clients USING gin (phone gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_clients_name_trgm
    ON mobile_device_repair.clients USING gin (full_name gin_trgm_ops);

CREATE TABLE IF NOT EXISTS mobile_device_repair.devices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id UUID NOT NULL REFERENCES mobile_device_repair.clients (id) ON DELETE CASCADE,
    manufacturer VARCHAR(255) NOT NULL,
    model VARCHAR(255) NOT NULL,
    imei_or_serial VARCHAR(100) NOT NULL,
    intake_condition TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_devices_client_id ON mobile_device_repair.devices (client_id);
CREATE INDEX IF NOT EXISTS idx_devices_model_trgm
    ON mobile_device_repair.devices USING gin (model gin_trgm_ops);

CREATE TABLE IF NOT EXISTS mobile_device_repair.services (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(500) NOT NULL,
    price_rub NUMERIC(12, 2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_services_price CHECK (price_rub >= 0)
);

CREATE INDEX IF NOT EXISTS idx_services_name_trgm
    ON mobile_device_repair.services USING gin (name gin_trgm_ops);

CREATE TABLE IF NOT EXISTS mobile_device_repair.repair_orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id UUID NOT NULL REFERENCES mobile_device_repair.clients (id) ON DELETE RESTRICT,
    device_id UUID NOT NULL REFERENCES mobile_device_repair.devices (id) ON DELETE RESTRICT,
    intake_date DATE NOT NULL,
    status mobile_device_repair.repair_status NOT NULL DEFAULT 'accepted',
    problem_description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_orders_status ON mobile_device_repair.repair_orders (status);
CREATE INDEX IF NOT EXISTS idx_orders_intake_date ON mobile_device_repair.repair_orders (intake_date);
CREATE INDEX IF NOT EXISTS idx_orders_client_id ON mobile_device_repair.repair_orders (client_id);
CREATE INDEX IF NOT EXISTS idx_orders_device_id ON mobile_device_repair.repair_orders (device_id);

CREATE TABLE IF NOT EXISTS mobile_device_repair.order_service_lines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID NOT NULL REFERENCES mobile_device_repair.repair_orders (id) ON DELETE CASCADE,
    service_id UUID NOT NULL REFERENCES mobile_device_repair.services (id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price_rub NUMERIC(12, 2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_osl_qty CHECK (quantity > 0),
    CONSTRAINT chk_osl_price CHECK (unit_price_rub >= 0),
    CONSTRAINT uq_order_service UNIQUE (order_id, service_id)
);

CREATE INDEX IF NOT EXISTS idx_osl_order_id ON mobile_device_repair.order_service_lines (order_id);

-- Учётная запись администратора по умолчанию (пароль: admin123).
INSERT INTO mobile_device_repair.users (email, password_hash, full_name, role)
VALUES (
    'admin@repair.local',
    '$2b$12$2BFOy30Fe1qdos48DI7PYegFDbwixDECXfPVFHjBum4e6PoKgLraW',
    'Администратор',
    'admin'
) ON CONFLICT (email) DO NOTHING;
