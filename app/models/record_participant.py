"""
RecordParticipant model — links a user to a bill record with amount and direction.
"""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants import ParticipantStatus
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.bill_record import BillRecord
    from app.models.user import User


class RecordParticipant(Base):
    __tablename__ = "record_participants"
    __table_args__ = (
        UniqueConstraint("record_id", "user_id", name="uk_record_user"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_id: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=ParticipantStatus.EXPENSE
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # --- Relationships ---
    record: Mapped["BillRecord"] = relationship(
        "BillRecord", back_populates="participants", lazy="selectin"
    )
    user: Mapped["User"] = relationship("User", lazy="selectin")
