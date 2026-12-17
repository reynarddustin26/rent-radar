from .config import SearchCriteria
from .models import Listing


def matches(listing: Listing, c: SearchCriteria) -> bool:
    suburbs = {s.name.lower() for s in c.suburbs}
    return (
        listing.suburb.lower() in suburbs
        and listing.bedrooms >= c.min_bedrooms
        and listing.bathrooms >= c.min_bathrooms
        and listing.parking >= c.min_parking
        and (listing.weekly_rent is None or listing.weekly_rent <= c.max_rent_per_week)
    )