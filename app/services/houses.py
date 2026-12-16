from sqlalchemy import exists, func, or_, select
from sqlalchemy.orm import Session

from app.models import House, HouseStatus, Quote, QuoteStatus, User
from app.schemas.house import HouseCreate, HouseOwnerOut, HousePublicOut
from app.services.errors import NotFoundError


def create_house(db: Session, owner: User, data: HouseCreate) -> House:
    house = House(owner_id=owner.id, **data.model_dump())
    db.add(house)
    db.commit()
    db.refresh(house)
    return house


def _quote_count():
    return (
        select(func.count(Quote.id))
        .where(Quote.house_id == House.id, Quote.status != QuoteStatus.WITHDRAWN)
        .correlate(House)
        .scalar_subquery()
    )


def get_owned_house(db: Session, house_id: int, owner: User) -> House:
    """The house only if it belongs to this owner. Someone else's house = 404 (we don't reveal it exists)."""
    house = db.scalar(select(House).where(House.id == house_id, House.owner_id == owner.id))
    if house is None:
        raise NotFoundError("Project not found")
    return house


def get_owner_house(db: Session, house_id: int, owner: User) -> HouseOwnerOut:
    row = db.execute(
        select(House, _quote_count()).where(House.id == house_id, House.owner_id == owner.id)
    ).first()
    if row is None:
        raise NotFoundError("Project not found")
    house, count = row
    return HouseOwnerOut.model_validate(house).model_copy(update={"quote_count": count})


def list_owner_houses(db: Session, owner: User) -> list[HouseOwnerOut]:
    rows = db.execute(
        select(House, _quote_count())
        .where(House.owner_id == owner.id)
        .order_by(House.created_at.desc(), House.id.desc())
    ).all()
    return [
        HouseOwnerOut.model_validate(house).model_copy(update={"quote_count": count})
        for house, count in rows
    ]


def list_open_houses(db: Session, state: str | None = None) -> list[HousePublicOut]:
    query = select(House).where(House.status == HouseStatus.OPEN)
    if state:
        query = query.where(House.state == state)
    houses = db.scalars(query.order_by(House.created_at.desc(), House.id.desc())).all()
    # Open houses never have an accepted quote, so the address is never sent here.
    return [HousePublicOut.from_house(h) for h in houses]


def get_house_for_installer(db: Session, house_id: int, installer: User) -> HousePublicOut:
    """An installer sees a house if it is open or they already quoted on it.

    They see the address only if their quote was accepted.
    """
    has_my_quote = exists().where(Quote.house_id == House.id, Quote.installer_id == installer.id)
    house = db.scalar(
        select(House).where(
            House.id == house_id, or_(House.status == HouseStatus.OPEN, has_my_quote)
        )
    )
    if house is None:
        raise NotFoundError("Project not found")

    accepted = db.scalar(
        select(
            exists().where(
                Quote.house_id == house.id,
                Quote.installer_id == installer.id,
                Quote.status == QuoteStatus.ACCEPTED,
            )
        )
    )
    return HousePublicOut.from_house(house, reveal_address=bool(accepted))
