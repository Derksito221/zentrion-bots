-- Ejecutar en el SQL Editor de Supabase para crear las tablas necesarias.

-- Tabla de solicitudes Premium
CREATE TABLE IF NOT EXISTS premium_requests (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    username TEXT DEFAULT '',
    status TEXT DEFAULT 'pending',
    proof_message_id TEXT DEFAULT '',
    proof_url TEXT DEFAULT '',
    access_token TEXT DEFAULT '',
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tabla de métricas de usuarios
CREATE TABLE IF NOT EXISTS user_metrics (
    user_id BIGINT PRIMARY KEY,
    started_test INTEGER DEFAULT 0,
    finished_test INTEGER DEFAULT 0,
    clicks_simulator INTEGER DEFAULT 0,
    score INTEGER DEFAULT 0
);

-- Trigger para updated_at en premium_requests
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS premium_requests_updated_at ON premium_requests;
CREATE TRIGGER premium_requests_updated_at
    BEFORE UPDATE ON premium_requests
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
