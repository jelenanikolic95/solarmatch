from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import HouseStatus, RoofType
from app.models.types import str_enum

if TYPE_CHECKING:
    from app.models.quote import Quote
    from app.models.user import User


class House(Base):
    __tablename__ = "houses"
    __table_args__ = (
        CheckConstraint("zip_code ~ '^[0-9]{5}$'", name="zip_code_format"),
        CheckConstraint("state ~ '^[A-Z]{2}$'", name="state_format"),
        CheckConstraint("avg_monthly_bill > 0", name="avg_monthly_bill_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    street_address: Mapped[str] = mapped_column(String(255))
    zip_code: Mapped[str] = mapped_column(String(5))
    state: Mapped[str] = mapped_column(String(2), index=True)
    avg_monthly_bill: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    roof_type: Mapped[RoofType] = mapped_column(str_enum(RoofType, "roof_type"))
    note: Mapped[str | None] = mapped_column(Text)

    status: Mapped[HouseStatus] = mapped_column(
        str_enum(HouseStatus, "house_status"),
        default=HouseStatus.OPEN,
        server_default=HouseStatus.OPEN.value,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    owner: Mapped["User"] = relationship()
    quotes: Mapped[list["Quote"]] = relationship(
        back_populates="house", cascade="all, delete-orphan"
    )
