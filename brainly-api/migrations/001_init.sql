-- 001_init.sql — Database foundation
-- Creates users, organizations, knowledge_sources, document_chunks with RLS.

-- pgvector extension (needed for document_chunks.embedding)
CREATE EXTENSION IF NOT EXISTS vector;

-- Users table (MVP: org_id = user_id, 1:1 with organizations)
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    hashed_password TEXT NOT NULL,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    is_superuser BOOLEAN NOT NULL DEFAULT FALSE,
    totp_secret JSONB,
    backup_codes TEXT[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Organizations table (1:1 with users in MVP: id = users.id)
CREATE TABLE organizations (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    branding JSONB NOT NULL DEFAULT '{}',
    settings JSONB NOT NULL DEFAULT '{}',
    widget_token_hash TEXT,
    plan TEXT NOT NULL DEFAULT 'free',
    credits_monthly INTEGER NOT NULL DEFAULT 500,
    credits_used INTEGER NOT NULL DEFAULT 0,
    trial_ends_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Knowledge sources
CREATE TABLE knowledge_sources (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    type TEXT NOT NULL,
    url_or_path TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    chunk_count INTEGER NOT NULL DEFAULT 0,
    last_synced_at TIMESTAMPTZ,
    auto_sync BOOLEAN NOT NULL DEFAULT FALSE,
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Document chunks (pgvector 384-dim embeddings)
CREATE TABLE document_chunks (
    id UUID PRIMARY KEY,
    org_id UUID NOT NULL REFERENCES organizations(id),
    source_id UUID NOT NULL REFERENCES knowledge_sources(id),
    content TEXT NOT NULL,
    embedding VECTOR(384),
    chunk_hash TEXT NOT NULL UNIQUE,
    token_count INTEGER,
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Enable RLS on all org-scoped tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE knowledge_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE document_chunks ENABLE ROW LEVEL SECURITY;

-- RLS policies: org_id = current_setting('app.current_org_id')::uuid
-- users: org_id == user id (MVP single-user per account)
CREATE POLICY org_isolation ON users
  USING (id = current_setting('app.current_org_id')::uuid);
-- organizations: id == org_id
CREATE POLICY org_isolation ON organizations
  USING (id = current_setting('app.current_org_id')::uuid);
-- knowledge_sources / document_chunks: filter by org_id column
CREATE POLICY org_isolation ON knowledge_sources
  USING (org_id = current_setting('app.current_org_id')::uuid);
CREATE POLICY org_isolation ON document_chunks
  USING (org_id = current_setting('app.current_org_id')::uuid);
