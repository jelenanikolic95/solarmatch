from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, StatementError
from sqlalchemy.orm import Session

from app.models import House, Quote, QuoteStatus, RoofType, User, UserRole


def make_user(db: Session, email: str, role: UserRole) -> User:
    user = User(email=email, password_hash="x", name=email, role=role)
    db.add(user)
    db.flush()
    return user


def make_house(db: Session, owner: User, **overrides) -> House:
    data = dict(
        owner_id=owner.id,
        street_address="123 Sunny St",
        zip_code="94103",
        state="CA",
        avg_monthly_bill=Decimal("180.50"),
        roof_type=RoofType.ASPHALT_SHINGLE,
    )
    house = House(**(data | overrides))
    db.add(house)
    db.flush()
    return house


def make_quote(db: Session, house: House, installer: User, **overrides) -> Quote:
    data = dict(
        house_id=house.id,
        installer_id=installer.id,
        system_size_kw=Decimal("7.5"),
        total_price=Decimal("21000.00"),
        panel_manufacturer="SunPower",
        panel_count=18,
        warranty_years=25,
        annual_production_kwh=10500,
    )
    quote = Quote(**(data | overrides))
    db.add(quote)
    db.flush()
    return quote


@pytest.fixture
def homeowner(db: Session) -> User:
    return make_user(db, "home@example.com", UserRole.HOMEOWNER)


@pytest.fixture
def installer(db: Session) -> User:
    return make_user(db, "installer@example.com", UserRole.INSTALLER)


@pytest.fixture
def house(db: Session, homeowner: User) -> House:
    return make_house(db, homeowner)


def test_defaults_and_money_roundtrip(db, house, installer):
    quote = make_quote(db, house, installer)
    db.refresh(quote)
    db.refresh(house)

    assert house.status == "open"
    assert quote.status == QuoteStatus.PENDING
    assert quote.total_price == Decimal("21000.00")
    assert isinstance(quote.total_price, Decimal)


def test_price_per_watt_in_python(db, house, installer):
    quote = make_quote(db, house, installer)
    assert quote.price_per_watt == Decimal("2.80")


def test_price_per_watt_in_sql_matches_python(db, house, installer):
    quote = make_quote(
        db, house, installer, total_price=Decimal("20005.00"), system_size_kw=Decimal("7.00")
    )
    # 20005 / 7000 = 2.857… → 2.86
    from_db = db.scalar(select(Quote.price_per_watt).where(Quote.id == quote.id))
    assert from_db == quote.price_per_watt == Decimal("2.86")


@pytest.mark.parametrize(
    "field, value",
    [
        ("system_size_kw", Decimal("0")),
        ("total_price", Decimal("-1.00")),
        ("total_price", Decimal("0")),
        ("panel_count", 0),
        ("warranty_years", -5),
        ("annual_production_kwh", 0),
    ],
)
def test_quote_rejects_nonsense_values(db, house, installer, field, value):
    with pytest.raises(IntegrityError):
        make_quote(db, house, installer, **{field: value})


@pytest.mark.parametrize(
    "field, value",
    [
        ("zip_code", "1234"),
        ("zip_code", "ABCDE"),
        ("state", "ca"),
        ("state", "CAL"),
        ("avg_monthly_bill", Decimal("0")),
        ("roof_type", "thatch"),
    ],
)
def test_house_rejects_invalid_values(db, homeowner, field, value):
    with pytest.raises((StatementError, LookupError)):
        make_house(db, homeowner, **{field: value})


def test_only_one_accepted_quote_per_house(db, house, installer):
    other_installer = make_user(db, "other@example.com", UserRole.INSTALLER)
    make_quote(db, house, installer, status=QuoteStatus.ACCEPTED)

    with pytest.raises(IntegrityError):
        make_quote(db, house, other_installer, status=QuoteStatus.ACCEPTED)


def test_accepted_quotes_on_different_houses_are_fine(db, homeowner, house, installer):
    second_house = make_house(db, homeowner)
    make_quote(db, house, installer, status=QuoteStatus.ACCEPTED)
    make_quote(db, second_house, installer, status=QuoteStatus.ACCEPTED)


def test_email_is_unique(db, homeowner):
    with pytest.raises(IntegrityError):
        make_user(db, "home@example.com", UserRole.INSTALLER)
