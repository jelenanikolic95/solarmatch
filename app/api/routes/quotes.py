from typing import Annotated

from fastapi import APIRouter, Body

from app.api.deps import DbSession, Homeowner, Installer
from app.models import Quote
from app.schemas.quote import HomeownerQuoteOut, InstallerQuoteOut, QuoteAccept, QuoteCreate
from app.services import quotes as quote_service

router = APIRouter(prefix="/quotes", tags=["quotes"])


@router.get("/mine", response_model=list[InstallerQuoteOut])
def my_quotes(db: DbSession, installer: Installer, house_id: int | None = None) -> list[Quote]:
    return quote_service.list_installer_quotes(db, installer, house_id)


@router.put("/{quote_id}", response_model=InstallerQuoteOut)
def update_quote(quote_id: int, data: QuoteCreate, db: DbSession, installer: Installer) -> Quote:
    return quote_service.update_quote(db, quote_id, installer, data)


@router.post("/{quote_id}/withdraw", response_model=InstallerQuoteOut)
def withdraw_quote(quote_id: int, db: DbSession, installer: Installer) -> Quote:
    return quote_service.withdraw_quote(db, quote_id, installer)


@router.post("/{quote_id}/accept", response_model=HomeownerQuoteOut)
def accept_quote(
    quote_id: int,
    db: DbSession,
    owner: Homeowner,
    data: Annotated[QuoteAccept | None, Body()] = None,
) -> Quote:
    expected = data.expected_updated_at if data else None
    return quote_service.accept_quote(db, quote_id, owner, expected_updated_at=expected)
