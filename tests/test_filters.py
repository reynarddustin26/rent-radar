from rent_radar.config import SearchCriteria, Suburb
from rent_radar.filters import matches
from rent_radar.models import Listing, parse_weekly_rent

CRITERIA = SearchCriteria(
    suburbs=[Suburb(name="Parramatta", state="NSW", postcode="2150")],
    max_rent_per_week=650,
    min_bedrooms=2,
)


def make_listing(**changes) -> Listing:
    base = dict(id="1", source="test", address="1 Test St", suburb="Parramatta",
                price_text="$600 per week", weekly_rent=600, bedrooms=2,
                bathrooms=1, parking=1, url="https://example.com")
    base.update(changes)
    return Listing(**base)


def test_parse_weekly_rent():
    assert parse_weekly_rent("$650 per week") == 650
    assert parse_weekly_rent("$1,200 pw") == 1200
    assert parse_weekly_rent("Contact agent") is None


def test_good_listing_matches():
    assert matches(make_listing(), CRITERIA)


def test_too_expensive():
    assert not matches(make_listing(weekly_rent=700), CRITERIA)


def test_wrong_suburb():
    assert not matches(make_listing(suburb="Blacktown"), CRITERIA)


def test_not_enough_bedrooms():
    assert not matches(make_listing(bedrooms=1), CRITERIA)


def test_no_price_is_kept():
    assert matches(make_listing(weekly_rent=None), CRITERIA)