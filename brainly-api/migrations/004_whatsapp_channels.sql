-- 004_whatsapp_channels.sql — WhatsApp channel connections (T14)
-- One row per connected WhatsApp Business number per org; org_id FK + RLS.

CREATE TABLE whatsapp_channels (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    phone_number_id TEXT NOT NULL UNIQUE,
    waba_id TEXT NOT NULL,
    access_token_encrypted TEXT NOT NULL,
    webhook_verify_token TEXT,
    templates JSONB NOT NULL DEFAULT '{}',
    connected_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_whatsapp_channels_org_id ON whatsapp_channels(org_id);

ALTER TABLE whatsapp_channels ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON whatsapp_channels
  USING (org_id = current_setting('app.current_org_id')::uuid);
