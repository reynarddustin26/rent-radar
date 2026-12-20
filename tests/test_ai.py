import pytest

from rent_radar import main
from rent_radar.analyst import Review, listing_text
from rent_radar.config import AiSettings, SearchCriteria, Suburb
from rent_radar.models import Listing

CRITERIA = SearchCriteria(suburbs=[Suburb(name="Mascot", state="NSW", postcode="2020")],
                          max_rent_per_week=850)
SETTINGS = AiSettings(draft_min_score=70)
LISTING = Listing(id="1", source="test", address="1 Test St, Mascot", suburb="Mascot",
                  price_text="$800 per week", weekly_rent=800, bedrooms=2,
                  bathrooms=1, parking=1, url="https://example.com")


def fake_review(score):
    return lambda listing, settings, budget: Review(
        clean_address="1 Test St, Mascot NSW 2020", score=score, summary="Test")


def test_good_listing_gets_a_draft(monkeypatch):
    monkeypatch.setattr(main, "review_listing", fake_review(85))
    monkeypatch.setattr(main, "draft_enquiry", lambda l, r, s: "Hi, is it available?")
    assert main.ai_cells(LISTING, CRITERIA, SETTINGS) == [
        "1 Test St, Mascot NSW 2020", 85, "Test", "Hi, is it available?"]


def test_weak_listing_gets_no_draft(monkeypatch):
    monkeypatch.setattr(main, "review_listing", fake_review(40))
    monkeypatch.setattr(main, "draft_enquiry", lambda *a: pytest.fail("should not draft"))
    assert main.ai_cells(LISTING, CRITERIA, SETTINGS)[3] == ""


def test_refusal_leaves_blanks(monkeypatch):
    monkeypatch.setattr(main, "review_listing", lambda *a: None)
    assert main.ai_cells(LISTING, CRITERIA, SETTINGS) == ["", "", "", ""]


def test_listing_text_includes_price_and_budget():
    text = listing_text(LISTING, 850)
    assert "$800 per week" in text and "$850" in text