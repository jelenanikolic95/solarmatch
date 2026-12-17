from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import House, HouseStatus, Quote, QuoteSort, QuoteStatus, User
from app.schemas.quote import QuoteCreate
from app.services.errors import ConflictError, NotFoundError
from app.services.houses import get_owned_house

SORT_ORDER = {
    QuoteSort.TOTAL_PRICE: [Quote.total_price.asc()],
    QuoteSort.PRICE_PER_WATT: [Quote.price_per_watt.asc(), Quote.total_price.asc()],
    QuoteSort.WARRANTY: [Quote.warranty_years.desc(), Quote.total_price.asc()],
}


def submit_quote(db: Session, house_id: int, installer: User, data: QuoteCreate) -> Quote:
    house = db.scalar(select(House).where(House.id == house_id).with_for_update())
    if house is None:
        raise NotFoundError("Project not found")
    if house.status != HouseStatus.OPEN:
        raise ConflictError("This project is closed and no longer accepts quotes")

    quote = Quote(house_id=house.id, installer_id=installer.id, **data.model_dump())
    db.add(quote)
    db.commit()
    db.refresh(quote)
    return quote


def list_installer_quotes(
    db: Session, installer: User, house_id: int | None = None
) -> list[Quote]:
    query = (
        select(Quote)
        .where(Quote.installer_id == installer.id)
        .options(selectinload(Quote.house))
        .order_by(Quote.created_at.desc(), Quote.id.desc())
    )
    if house_id is not None:
        query = query.where(Quote.house_id == house_id)
    return list(db.scalars(query).all())


def _lock_own_pending_quote(db: Session, quote_id: int, installer: User, action: str) -> Quote:
    house_id = db.scalar(
        select(Quote.house_id).where(Quote.id == quote_id, Quote.installer_id == installer.id)
    )
    if house_id is None:
        raise NotFoundError("Quote not found")

    db.execute(select(House.id).where(House.id == house_id).with_for_update())
    quote = db.scalar(
        select(Quote)
        .where(Quote.id == quote_id)
        .options(selectinload(Quote.house))
        .execution_options(populate_existing=True)
    )
    assert quote is not None
    if quote.status != QuoteStatus.PENDING:
        raise ConflictError(f"Only pending quotes can be {action} (this one is {quote.status})")
    return quote


def update_quote(db: Session, quote_id: int, installer: User, data: QuoteCreate) -> Quote:
    quote = _lock_own_pending_quote(db, quote_id, installer, "edited")
    for field, value in data.model_dump().items():
        setattr(quote, field, value)
    db.commit()
    db.refresh(quote)
    return quote


def withdraw_quote(db: Session, quote_id: int, installer: User) -> Quote:
    quote = _lock_own_pending_quote(db, quote_id, installer, "withdrawn")
    quote.status = QuoteStatus.WITHDRAWN
    db.commit()
    db.refresh(quote)
    return quote


def list_house_quotes(
    db: Session, house_id: int, owner: User, sort: QuoteSort = QuoteSort.TOTAL_PRICE
) -> list[Quote]:
    """Quotes on the owner's house, sorted. Withdrawn quotes are not shown."""
    get_owned_house(db, house_id, owner)
    return list(
        db.scalars(
            select(Quote)
            .where(Quote.house_id == house_id, Quote.status != QuoteStatus.WITHDRAWN)
            .options(selectinload(Quote.installer))
            .order_by(*SORT_ORDER[sort], Quote.id.asc())
        ).all()
    )


def accept_quote(
    db: Session, quote_id: int, owner: User, *, expected_updated_at: datetime | None = None
) -> Quote:
    house_id = db.scalar(
        select(Quote.house_id)
        .join(House, House.id == Quote.house_id)
        .where(Quote.id == quote_id, House.owner_id == owner.id)
    )
    if house_id is None:
        raise NotFoundError("Quote not found")

    house = db.scalar(
        select(House).where(House.id == house_id).with_for_update().execution_options(
            populate_existing=True
        )
    )
    assert house is not None
    if house.status != HouseStatus.OPEN:
        raise ConflictError("This project is already closed — a quote has been accepted")

    quote = db.scalar(
        select(Quote).where(Quote.id == quote_id).execution_options(populate_existing=True)
    )
    assert quote is not None
    if quote.status != QuoteStatus.PENDING:
        raise ConflictError(f"Only pending quotes can be accepted (this one is {quote.status})")
    if expected_updated_at is not None and quote.updated_at != expected_updated_at:
        raise ConflictError(
            "The installer changed this quote after you opened it. "
            "Review the new values before accepting.",
            code="quote_changed",
        )

    quote.status = QuoteStatus.ACCEPTED
    db.execute(
        update(Quote)
        .where(
            Quote.house_id == house.id,
            Quote.id != quote.id,
            Quote.status == QuoteStatus.PENDING,
        )
        .values(status=QuoteStatus.DECLINED)
    )
    house.status = HouseStatus.CLOSED
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError("This project is already closed — a quote has been accepted") from None

    db.refresh(quote)
    return quote
