#!/usr/bin/env python
"""Seed development data."""

import asyncio
import os
import sys
from uuid import uuid4
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine


async def main():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("ERROR: DATABASE_URL not set")
        return 1

    engine = create_async_engine(db_url)
    try:
        async with engine.connect() as conn:
            # Create a dev user and org
            user_id = uuid4()
            org_id = user_id  # MVP: org_id = user_id

            await conn.execute(text("""
                INSERT INTO users (id, email, hashed_password, is_verified, is_superuser, created_at, updated_at)
                VALUES (:id, 'dev@brainly.local', '$2b$12$fakehashedpassword', true, false, now(), now())
                ON CONFLICT (email) DO NOTHING
            """), {"id": user_id})

            await conn.execute(text("""
                INSERT INTO organizations (id, name, slug, plan, credits_monthly, credits_used, created_at)
                VALUES (:id, 'Dev Organization', 'dev-org', 'growth', 25000, 0, now())
                ON CONFLICT (id) DO NOTHING
            """), {"id": org_id})

            await conn.commit()
            print(f"OK: Seeded dev user {user_id} and org {org_id}")
        return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1
    finally:
        await engine.dispose()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))