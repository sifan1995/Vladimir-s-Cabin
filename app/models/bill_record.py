"""
BillRecord model — a single entry in a bill (expense or game).
"""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Dict, List

from sqlalchemy import DateTime, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants import RecordType
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.bill import Bill
    from app.models.record_participant import RecordParticipant
    from app.models.user import User


class BillRecord(Base):
    __tablename__ = "bill_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bill_id: Mapped[int] = mapped_column(Integer, nullable=False)
    type: Mapped[str] = mapped_column(
        String(16), nullable=False, default=RecordType.EXPENSE
    )
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, default=None)
    total_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2), default=None
    )
    payer_id: Mapped[int | None] = mapped_column(Integer, default=None)
    game_data: Mapped[Dict[str, Any] | None] = mapped_column(JSON, default=None)
    creator_id: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # --- Relationships ---
    bill: Mapped["Bill"] = relationship("Bill", back_populates="records", lazy="selectin")
    payer: Mapped["User | None"] = relationship(
        "User", foreign_keys=[payer_id], lazy="selectin"
    )
    creator: Mapped["User"] = relationship(
        "User", foreign_keys=[creator_id], lazy="selectin"
    )
    participants: Mapped[List["RecordParticipant"]] = relationship(
        "RecordParticipant",
        back_populates="record",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
