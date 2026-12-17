import json
from .models import Listing, parse_weekly_rent


class SampleSource:
    """Reads fake listings from a JSON file, for building and testing."""

    def __init__(self, path: str = "samples/sample_listings.json"):
        self.path = path

    def get_listings(self, criteria) -> list[Listing]:
        with open(self.path, encoding="utf-8") as f:
            raw = json.load(f)
        return [Listing(**item, weekly_rent=parse_weekly_rent(item["price_text"]))
                for item in raw]