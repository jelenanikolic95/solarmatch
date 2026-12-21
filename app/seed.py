from decimal import Decimal

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import House, Quote, RoofType, User, UserRole

DEMO_PASSWORD = "Solar2026!"
OLD_PLACEHOLDER = "!dev-no-login"

USERS = [
    ("hannah@example.com", "Hannah Rivera", UserRole.HOMEOWNER),
    ("marcus@example.com", "Marcus Chen", UserRole.HOMEOWNER),
    ("sales@sunrisesolar.example", "Sunrise Solar Co.", UserRole.INSTALLER),
    ("hello@brightpeak.example", "Bright Peak Energy", UserRole.INSTALLER),
]

HOUSES = {
    "hannah@example.com": [
        (
            "482 Juniper Lane",
            "92101",
            "CA",
            "214.50",
            RoofType.ASPHALT_SHINGLE,
            "South-facing roof, no shade after 10am.",
        ),
        ("17 Mesa Verde Dr", "85004", "AZ", "289.00", RoofType.TILE, None),
    ],
    "marcus@example.com": [
        ("903 Live Oak St", "78701", "TX", "176.25", RoofType.METAL, "Roof replaced in 2022."),
        ("55 Harbor View Rd", "94110", "CA", "142.80", RoofType.FLAT, None),
    ],
}

QUOTES = [
    (
        "482 Juniper Lane",
        "sales@sunrisesolar.example",
        "7.5",
        "21000",
        "Qcells",
        18,
        25,
        10500,
        "We can start in three weeks.",
    ),
    (
        "482 Juniper Lane",
        "hello@brightpeak.example",
        "8.2",
        "23780",
        "REC",
        20,
        30,
        11600,
        "Includes a 30-year workmanship warranty.",
    ),
    (
        "903 Live Oak St",
        "sales@sunrisesolar.example",
        "6.4",
        "17280",
        "Qcells",
        16,
        25,
        9100,
        None,
    ),
]


def add_quotes(db) -> None:
    for street, email, kw, price, maker, panels, warranty, kwh, message in QUOTES:
        house = db.scalar(select(House).where(House.street_address == street))
        installer = db.scalar(select(User).where(User.email == email))
        if house is None or installer is None:
            print(f"skip  quote {email} -> {street} (house or installer missing)")
            continue
        exists = db.scalar(
            select(Quote.id).where(Quote.house_id == house.id, Quote.installer_id == installer.id)
        )
        if exists:
            print(f"skip  quote {email} -> {street} (already exists)")
            continue
        db.add(
            Quote(
                house_id=house.id,
                installer_id=installer.id,
                system_size_kw=Decimal(kw),
                total_price=Decimal(price),
                panel_manufacturer=maker,
                panel_count=panels,
                warranty_years=warranty,
                annual_production_kwh=kwh,
                message=message,
            )
        )
        print(f"added quote {email} -> {street}")


def main() -> None:
    password_hash = hash_password(DEMO_PASSWORD)
    with SessionLocal() as db:
        for email, name, role in USERS:
            existing = db.scalar(select(User).where(User.email == email))
            if existing:
                if existing.password_hash == OLD_PLACEHOLDER:
                    existing.password_hash = password_hash
                    print(f"pass  {email} (demo password set)")
                else:
                    print(f"skip  {email} (already exists)")
                continue
            user = User(email=email, name=name, role=role, password_hash=password_hash)
            db.add(user)
            db.flush()
            for street, zip_code, state, bill, roof, note in HOUSES.get(email, []):
                db.add(
                    House(
                        owner_id=user.id,
                        street_address=street,
                        zip_code=zip_code,
                        state=state,
                        avg_monthly_bill=Decimal(bill),
                        roof_type=roof,
                        note=note,
                    )
                )
            print(f"added {email} ({role.value})")
        db.flush()
        add_quotes(db)
        db.commit()


if __name__ == "__main__":
    main()
