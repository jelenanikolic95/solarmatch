from decimal import Decimal

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import House, RoofType, User, UserRole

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
        db.commit()


if __name__ == "__main__":
    main()
