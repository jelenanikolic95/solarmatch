from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import QuoteStatus
from app.models.types import str_enum

if TYPE_CHECKING:
    from app.models.house import House
    from app.models.user import User

CENT = Decimal("0.01")


class Quote(Base):
    __tablename__ = "quotes"
    __table_args__ = (
        CheckConstraint("system_size_kw > 0", name="system_size_kw_positive"),
        CheckConstraint("total_price > 0", name="total_price_positive"),
        CheckConstraint("panel_count > 0", name="panel_count_positive"),
        CheckConstraint("warranty_years > 0", name="warranty_years_positive"),
        CheckConstraint("annual_production_kwh > 0", name="annual_production_kwh_positive"),
        Index(
            "uq_quotes_one_accepted_per_house",
            "house_id",
            unique=True,
            postgresql_where="status = 'accepted'",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    house_id: Mapped[int] = mapped_column(ForeignKey("houses.id", ondelete="CASCADE"), index=True)
    installer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    system_size_kw: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    panel_manufacturer: Mapped[str] = mapped_column(String(120))
    panel_count: Mapped[int] = mapped_column(Integer)
    warranty_years: Mapped[int] = mapped_column(Integer)
    annual_production_kwh: Mapped[int] = mapped_column(Integer)
    message: Mapped[str | None] = mapped_column(Text)

    status: Mapped[QuoteStatus] = mapped_column(
        str_enum(QuoteStatus, "quote_status"),
        default=QuoteStatus.PENDING,
        server_default=QuoteStatus.PENDING.value,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.clock_timestamp()
    )

    house: Mapped["House"] = relationship(back_populates="quotes")
    installer: Mapped["User"] = relationship()

    @hybrid_property
    def price_per_watt(self) -> Decimal:
        watts = self.system_size_kw * 1000
        return (self.total_price / watts).quantize(CENT, rounding=ROUND_HALF_UP)

    @price_per_watt.inplace.expression
    @classmethod
    def _price_per_watt_expression(cls):
        return func.round(cls.total_price / (cls.system_size_kw * 1000), 2)
