"""
BillMember model — many-to-many join between Bill and User.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.bill import Bill
    from app.models.user import User


class BillMember(Base):
    __tablename__ = "bill_members"
    __table_args__ = (
        UniqueConstraint("bill_id", "user_id", name="uk_bill_user"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bill_id: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    joined_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # --- Relationships ---
    bill: Mapped["Bill"] = relationship("Bill", back_populates="members", lazy="selectin")
    user: Mapped["User"] = relationship("User", lazy="selectin")
