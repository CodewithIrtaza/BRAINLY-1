#!/usr/bin/env python
"""Live check for Neon Postgres + pgvector."""

import asyncio
import os
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

INSERT_SQL = "INSERT INTO test_live (name, embedding) VALUES ('test', '[0.1,0.2,0.3]')"


async def main():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("SKIP: DATABASE_URL not set")
        return 0

    engine = create_async_engine(db_url)
    try:
        async with engine.connect() as conn:
            # SELECT 1
            result = await conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
            print("OK: SELECT 1")

            # CREATE EXTENSION vector
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await conn.commit()
            print("OK: CREATE EXTENSION vector")

            # Vector operations
            dist = "SELECT '[1,2,3]'::vector(3) <-> '[4,5,6]'::vector(3) as dist"
            await conn.execute(text(dist))
            print("OK: Vector operations work")

            # Write, read, delete
            await conn.execute(text("""
                CREATE TEMP TABLE test_live (id SERIAL PRIMARY KEY, name TEXT, embedding vector(3))
            """))
            await conn.execute(text(INSERT_SQL))
            await conn.commit()
            print("OK: WRITE")

            result = await conn.execute(text("SELECT name FROM test_live WHERE name = 'test'"))
            assert result.fetchone()[0] == "test"
            print("OK: READ")

            await conn.execute(text("DELETE FROM test_live WHERE name = 'test'"))
            await conn.commit()
            result = await conn.execute(
                text("SELECT COUNT(*) FROM test_live WHERE name = 'test'")
            )
            assert result.scalar() == 0
            print("OK: DELETE")

        return 0
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        return 1
    finally:
        await engine.dispose()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
