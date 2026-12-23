"""Auth routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["auth"])


@router.post("/register")
async def register():
    return {"message": "Not implemented"}


@router.post("/login")
async def login():
    return {"message": "Not implemented"}


@router.post("/verify")
async def verify():
    return {"message": "Not implemented"}