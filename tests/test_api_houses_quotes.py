from app.models import House, HouseStatus, Quote, QuoteStatus
from tests.support import QUOTE, as_user, create_house


def test_address_revealed_only_to_accepted_installer(
    client, db, homeowner, installer, other_installer
):
    house = create_house(client, homeowner)
    q1 = client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(installer))
    client.post(f"/api/houses/{house['id']}/quotes", json=QUOTE, headers=as_user(other_installer))
    db.get(Quote, q1.json()["id"]).status = QuoteStatus.ACCEPTED
    db.get(House, house["id"]).status = HouseStatus.CLOSED
    db.flush()

    winner = client.get(f"/api/houses/{house['id']}", headers=as_user(installer)).json()
    loser = client.get(f"/api/houses/{house['id']}", headers=as_user(other_installer)).json()
    assert winner["street_address"] == "482 Juniper Lane"
    assert loser["street_address"] is None
