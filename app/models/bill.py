"""
Bill model — a travel expense / game tracking session.
"""

from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants import BillStatus
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.bill_member import BillMember
    from app.models.bill_record import BillRecord
    from app.models.user import User


class Bill(Base):
    __tablename__ = "bills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=BillStatus.ACTIVE
    )
    creator_id: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, default=None)

    # --- Relationships ---
    creator: Mapped["User"] = relationship(
        "User", foreign_keys=[creator_id], lazy="selectin"
    )
    members: Mapped[List["BillMember"]] = relationship(
        "BillMember", back_populates="bill", cascade="all, delete-orphan", lazy="selectin"
    )
    records: Mapped[List["BillRecord"]] = relationship(
        "BillRecord", back_populates="bill", cascade="all, delete-orphan", lazy="selectin"
    )
