"""Admin routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["admin"])


@router.get("/audit-logs")
async def get_audit_logs():
    return {"message": "Not implemented"}
