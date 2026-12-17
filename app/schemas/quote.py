from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from app.models import QuoteStatus
from app.schemas.house import HouseSummary


class QuoteCreate(BaseModel):
    system_size_kw: Annotated[Decimal, Field(gt=0, max_digits=7, decimal_places=2)]
    total_price: Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
    panel_manufacturer: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
    ]
    panel_count: Annotated[int, Field(gt=0, le=10_000)]
    warranty_years: Annotated[int, Field(gt=0, le=100)]
    annual_production_kwh: Annotated[int, Field(gt=0, le=100_000_000)]
    message: Annotated[str | None, StringConstraints(strip_whitespace=True, max_length=2000)] = (
        None
    )

    @field_validator("message")
    @classmethod
    def empty_message_is_none(cls, v: str | None) -> str | None:
        return v or None


class QuoteAccept(BaseModel):
    expected_updated_at: datetime | None = None


class QuoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    house_id: int
    system_size_kw: Decimal
    total_price: Decimal
    price_per_watt: Decimal
    panel_manufacturer: str
    panel_count: int
    warranty_years: int
    annual_production_kwh: int
    message: str | None
    status: QuoteStatus
    created_at: datetime
    updated_at: datetime


class InstallerQuoteOut(QuoteOut):
    """An installer's quote with basic house info (no address)."""

    house: HouseSummary


class InstallerInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class HomeownerQuoteOut(QuoteOut):
    """A quote as the homeowner sees it, with the installer's name."""

    installer: InstallerInfo
