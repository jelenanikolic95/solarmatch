from fastapi import APIRouter

from app.api.deps import DbSession, Homeowner, Installer
from app.models import Quote
from app.schemas.quote import HomeownerQuoteOut, InstallerQuoteOut
from app.services import quotes as quote_service

router = APIRouter(prefix="/quotes", tags=["quotes"])


@router.get("/mine", response_model=list[InstallerQuoteOut])
def my_quotes(db: DbSession, installer: Installer, house_id: int | None = None) -> list[Quote]:
    return quote_service.list_installer_quotes(db, installer, house_id)


@router.post("/{quote_id}/accept", response_model=HomeownerQuoteOut)
def accept_quote(quote_id: int, db: DbSession, owner: Homeowner) -> Quote:
    return quote_service.accept_quote(db, quote_id, owner)
