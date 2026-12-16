import re
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from app.core.us_states import normalize_state
from app.models import House, HouseStatus, RoofType

ZIP_RE = re.compile(r"^\d{5}$")


class HouseCreate(BaseModel):
    street_address: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)
    ]
    zip_code: str
    state: str
    avg_monthly_bill: Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]
    roof_type: RoofType
    note: Annotated[str | None, StringConstraints(strip_whitespace=True, max_length=2000)] = None

    @field_validator("zip_code")
    @classmethod
    def check_zip(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("This field is required")
        if not ZIP_RE.match(v):
            raise ValueError("ZIP code must be exactly 5 digits")
        return v

    @field_validator("state")
    @classmethod
    def check_state(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("This field is required")
        return normalize_state(v)

    @field_validator("note")
    @classmethod
    def empty_note_is_none(cls, v: str | None) -> str | None:
        return v or None


class HouseOwnerOut(BaseModel):
    """What the homeowner sees: everything, including the address."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    street_address: str
    zip_code: str
    state: str
    avg_monthly_bill: Decimal
    roof_type: RoofType
    note: str | None
    status: HouseStatus
    created_at: datetime
    quote_count: int = 0


class HousePublicOut(BaseModel):
    """What an installer sees. The address is None until their quote is accepted.

    Deliberately WITHOUT from_attributes: build it only via from_house(), so the
    address can't leak by automatically copying attributes from the model.
    """

    id: int
    zip_code: str
    state: str
    avg_monthly_bill: Decimal
    roof_type: RoofType
    note: str | None
    status: HouseStatus
    created_at: datetime
    street_address: str | None = None

    @classmethod
    def from_house(cls, house: "House", *, reveal_address: bool = False) -> "HousePublicOut":
        return cls(
            id=house.id,
            zip_code=house.zip_code,
            state=house.state,
            avg_monthly_bill=house.avg_monthly_bill,
            roof_type=house.roof_type,
            note=house.note,
            status=house.status,
            created_at=house.created_at,
            street_address=house.street_address if reveal_address else None,
        )


class HouseSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    zip_code: str
    state: str
    status: HouseStatus
