from typing import Annotated

from fastapi import APIRouter, Query, status
from pydantic import AfterValidator

from app.api.deps import DbSession, Homeowner, Installer
from app.core.us_states import normalize_state
from app.models import Quote, QuoteSort
from app.schemas.house import HouseCreate, HouseOwnerOut, HousePublicOut, HousePublicPage
from app.schemas.quote import HomeownerQuoteOut, QuoteCreate, QuoteOut
from app.services import houses as house_service
from app.services import quotes as quote_service

router = APIRouter(prefix="/houses", tags=["houses"])


@router.post("", response_model=HouseOwnerOut, status_code=status.HTTP_201_CREATED)
def create_house(data: HouseCreate, db: DbSession, owner: Homeowner):
    house = house_service.create_house(db, owner, data)
    return HouseOwnerOut.model_validate(house)


@router.get("/mine", response_model=list[HouseOwnerOut])
def my_houses(db: DbSession, owner: Homeowner):
    return house_service.list_owner_houses(db, owner)


@router.get("/mine/{house_id}", response_model=HouseOwnerOut)
def my_house(house_id: int, db: DbSession, owner: Homeowner):
    return house_service.get_owner_house(db, house_id, owner)


@router.get("/{house_id}/quotes", response_model=list[HomeownerQuoteOut])
def house_quotes(
    house_id: int, db: DbSession, owner: Homeowner, sort: QuoteSort = QuoteSort.TOTAL_PRICE
) -> list[Quote]:
    return quote_service.list_house_quotes(db, house_id, owner, sort)


@router.get("/open", response_model=HousePublicPage)
def open_houses(
    db: DbSession,
    installer: Installer,
    state: Annotated[
        str | None, Query(), AfterValidator(lambda v: v and normalize_state(v))
    ] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 6,
):
    return house_service.list_open_houses(db, state, page, page_size)


@router.get("/{house_id}", response_model=HousePublicOut)
def house_for_installer(house_id: int, db: DbSession, installer: Installer):
    return house_service.get_house_for_installer(db, house_id, installer)


@router.post("/{house_id}/quotes", response_model=QuoteOut, status_code=status.HTTP_201_CREATED)
def submit_quote(house_id: int, data: QuoteCreate, db: DbSession, installer: Installer) -> Quote:
    return quote_service.submit_quote(db, house_id, installer, data)
