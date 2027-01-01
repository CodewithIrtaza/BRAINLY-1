-- 006_actions.sql — Actions table (T16)
-- One row per configured action (sheets, airtable, booking, order_lookup, ticket, payment, custom_api).
-- org_id FK + RLS for tenant isolation.

CREATE TABLE actions (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    type TEXT NOT NULL,              -- "sheets" | "airtable" | "booking" | "order_lookup" | "ticket" | "payment" | "custom_api"
    config JSONB NOT NULL DEFAULT '{}',
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_actions_org_id ON actions(org_id);

ALTER TABLE actions ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON actions
  USING (org_id = current_setting('app.current_org_id')::uuid);
