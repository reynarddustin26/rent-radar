import re
from pydantic import BaseModel

HEADERS = ["listing_id", "source", "address", "suburb", "price", "weekly_rent",
           "beds", "baths", "parking", "url", "status",
           "clean_address", "score", "summary", "enquiry_draft"]


class Listing(BaseModel):
    id: str
    source: str
    address: str
    suburb: str
    price_text: str
    weekly_rent: int | None = None
    bedrooms: int
    bathrooms: int
    parking: int = 0
    url: str

    def to_row(self) -> list:
        return [self.id, self.source, self.address, self.suburb, self.price_text,
                self.weekly_rent or "", self.bedrooms, self.bathrooms, self.parking,
                self.url, "New"]


def parse_weekly_rent(text: str) -> int | None:
    """Turn '$650 per week' into 650. Returns None for 'Contact agent'."""
    match = re.search(r"\$\s?([\d,]+)", text or "")
    return int(match.group(1).replace(",", "")) if match else None