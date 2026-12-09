CREATE TABLE IF NOT EXISTS portfolio_leads (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(80) NOT NULL CHECK (char_length(name) BETWEEN 2 AND 80),
    email VARCHAR(254) NOT NULL,
    company VARCHAR(120),
    role VARCHAR(80),
    interest VARCHAR(24) NOT NULL CHECK (interest IN ('opportunity', 'project', 'technical', 'other')),
    message TEXT NOT NULL CHECK (char_length(message) BETWEEN 10 AND 2000),
    privacy_version VARCHAR(40) NOT NULL,
    consent_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    status VARCHAR(20) NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'in_progress', 'closed', 'deleted'))
);

CREATE INDEX IF NOT EXISTS idx_portfolio_leads_created_at
    ON portfolio_leads (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_portfolio_leads_status_created_at
    ON portfolio_leads (status, created_at DESC);

GRANT SELECT, INSERT, UPDATE ON portfolio_leads TO portfolio_app;
GRANT USAGE, SELECT ON SEQUENCE portfolio_leads_id_seq TO portfolio_app;
