"""Live test for Neon Postgres + pgvector."""

import os
import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL not set - skipping live Neon test",
)
async def test_neon_connection():
    """Test Neon connection: SELECT 1 + CREATE EXTENSION vector."""
    engine = create_async_engine(os.environ["DATABASE_URL"])
    
    try:
        async with engine.connect() as conn:
            # Test basic connectivity
            result = await conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
            print("OK: SELECT 1")
            
            # Test pgvector extension
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await conn.commit()
            print("OK: CREATE EXTENSION vector")
            
            # Test vector operations
            await conn.execute(text("SELECT '[1,2,3]'::vector(3) <-> '[4,5,6]'::vector(3) as dist"))
            print("OK: Vector operations work")
            
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise
    finally:
        await engine.dispose()


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL not set - skipping live Neon test",
)
async def test_neon_write_read_delete():
    """Test write, read, and delete operations."""
    engine = create_async_engine(os.environ["DATABASE_URL"])
    
    try:
        async with engine.connect() as conn:
            # Create test table
            await conn.execute(text("""
                CREATE TEMP TABLE test_live (
                    id SERIAL PRIMARY KEY,
                    name TEXT,
                    embedding vector(3)
                )
            """))
            
            # Write
            await conn.execute(text("""
                INSERT INTO test_live (name, embedding) VALUES ('test', '[0.1,0.2,0.3]')
            """))
            await conn.commit()
            print("OK: WRITE")
            
            # Read
            result = await conn.execute(text("SELECT name FROM test_live WHERE name = 'test'"))
            row = result.fetchone()
            assert row is not None and row[0] == "test"
            print("OK: READ")
            
            # Delete
            await conn.execute(text("DELETE FROM test_live WHERE name = 'test'"))
            await conn.commit()
            
            result = await conn.execute(text("SELECT COUNT(*) FROM test_live WHERE name = 'test'"))
            assert result.scalar() == 0
            print("OK: DELETE")
            
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        raise
    finally:
        await engine.dispose()