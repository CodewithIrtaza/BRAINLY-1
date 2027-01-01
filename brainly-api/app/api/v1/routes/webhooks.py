"""Webhooks routes - placeholder."""

from fastapi import APIRouter

router = APIRouter(prefix="", tags=["webhooks"])


@router.post("/whatsapp")
async def whatsapp_webhook():
    return {"message": "Not implemented"}


@router.post("/polar")
async def polar_webhook():
    return {"message": "Not implemented"}


@router.post("/xpay")
async def xpay_webhook():
    return {"message": "Not implemented"}
