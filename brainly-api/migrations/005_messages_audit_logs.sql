-- 005_messages_audit_logs.sql — Messages + audit logs (T15)
-- messages: one row per message in a conversation; flagged for answer flagging.
-- audit_logs: tamper-evident log of org-level changes (e.g. flagging).

CREATE TABLE messages (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    conversation_id UUID NOT NULL,
    role TEXT NOT NULL,              -- "user" | "assistant" | "agent" | "system"
    content TEXT NOT NULL,
    flagged BOOLEAN NOT NULL DEFAULT FALSE,
    citations JSONB NOT NULL DEFAULT '{}',
    tokens_used INTEGER,
    credits_charged INTEGER,
    model_used TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_messages_org_id ON messages(org_id);
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);

ALTER TABLE messages ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON messages
  USING (org_id = current_setting('app.current_org_id')::uuid);

CREATE TABLE audit_logs (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    actor_user_id UUID,
    action TEXT NOT NULL,
    before JSONB,
    after JSONB,
    ip_address TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_org_id ON audit_logs(org_id);

ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON audit_logs
  USING (org_id = current_setting('app.current_org_id')::uuid);
