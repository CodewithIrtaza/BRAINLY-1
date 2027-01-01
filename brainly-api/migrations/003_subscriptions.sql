-- 003_subscriptions.sql — Subscriptions table (T11)
-- Created when a Polar / XPay webhook reports subscription.created / renewal.
-- One row per org; org_id FK + RLS for tenant isolation.

CREATE TABLE subscriptions (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    provider TEXT NOT NULL,              -- "polar" | "xpay"
    provider_subscription_id TEXT NOT NULL UNIQUE,
    plan TEXT NOT NULL,                  -- "starter" | "growth"
    status TEXT NOT NULL,                -- "active" | "past_due" | "canceled" | "trialing"
    credits_granted INTEGER NOT NULL DEFAULT 0,
    current_period_end TIMESTAMPTZ,
    canceled_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_subscriptions_org_id ON subscriptions(org_id);

ALTER TABLE subscriptions ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation ON subscriptions
  USING (org_id = current_setting('app.current_org_id')::uuid);
