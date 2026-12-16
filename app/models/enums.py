import enum


class UserRole(enum.StrEnum):
    HOMEOWNER = "homeowner"
    INSTALLER = "installer"


class RoofType(enum.StrEnum):
    ASPHALT_SHINGLE = "asphalt_shingle"
    METAL = "metal"
    TILE = "tile"
    FLAT = "flat"


class HouseStatus(enum.StrEnum):
    OPEN = "open"
    CLOSED = "closed"


class QuoteStatus(enum.StrEnum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    WITHDRAWN = "withdrawn"


class QuoteSort(enum.StrEnum):
    TOTAL_PRICE = "total_price"
    PRICE_PER_WATT = "price_per_watt"
    WARRANTY = "warranty"
