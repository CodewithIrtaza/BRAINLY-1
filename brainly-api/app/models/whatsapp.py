"""WhatsApp channel models (T14)."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.core import Base


class WhatsAppChannel(Base):
    """A connected WhatsApp Business number for an org."""

    __tablename__ = "whatsapp_channels"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    org_id: Mapped[UUID] = mapped_column(
        ForeignKey("organizations.id"), nullable=False, index=True
    )
    phone_number_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    waba_id: Mapped[str] = mapped_column(String(64), nullable=False)
    access_token_encrypted: Mapped[str] = mapped_column(String(1024), nullable=False)
    webhook_verify_token: Mapped[str | None] = mapped_column(String(255), nullable=True)
    templates: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=func.to_jsonb("{}")
    )
    connected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
