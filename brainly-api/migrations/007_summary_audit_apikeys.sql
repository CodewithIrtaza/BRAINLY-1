-- 007_summary_audit_apikeys.sql — Conversations summary + audit log + API keys + webhook endpoints (T17)
-- conversations: adds the summary field (conversations table did not exist before).
-- audit_logs: already exists (005); this migration is referenced for completeness but creates no new audit table.
-- api_keys: org-scoped API keys (plaintext returned once at creation).
-- webhook_endpoints: org-scoped webhook endpoints.

-- Conversations table (referenced by messages.conversation_id; created here for the first time).
CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    visitor_id UUID REFERENCES users(id),
    channel TEXT NOT NULL,              -- "widget" | "whatsapp"
    status TEXT NOT NULL DEFAULT 'ongoing',  -- "ongoing" | "ended" | "escalated"
    language TEXT NOT NULL DEFAULT 'en',     -- "en" | "ur" | "ur-Roman"
    visitor_profile JSONB NOT NULL DEFAULT '{}',
    tags JSONB NOT NULL DEFAULT '[]',
    summary TEXT,                        -- populated after escalation (T17)
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    escalated_at TIMESTAMPTZ
);

CREATE INDEX idx_conversations_org_id ON conversations(org_id);
CREATE INDEX idx_conversations_visitor_id ON conversations(visitor_id);

ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON conversations
  USING (org_id = current_setting('app.current_org_id')::uuid);

-- API keys (T17). Plaintext key returned once at creation; stored as a hash.
CREATE TABLE api_keys (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    name TEXT NOT NULL,
    key_hash TEXT NOT NULL UNIQUE,
    scopes JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_api_keys_org_id ON api_keys(org_id);

ALTER TABLE api_keys ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON api_keys
  USING (org_id = current_setting('app.current_org_id')::uuid);

-- Webhook endpoints (T17).
CREATE TABLE webhook_endpoints (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    url TEXT NOT NULL,
    events JSONB NOT NULL DEFAULT '[]',
    secret TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_webhook_endpoints_org_id ON webhook_endpoints(org_id);

ALTER TABLE webhook_endpoints ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON webhook_endpoints
  USING (org_id = current_setting('app.current_org_id')::uuid);
