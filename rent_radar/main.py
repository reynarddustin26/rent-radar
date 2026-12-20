import anthropic

from .analyst import review_listing
from .config import load_ai_settings, load_criteria
from .filters import matches
from .messenger import draft_enquiry
from .sheet import existing_ids, open_sheet, save_rows
from .sources import GmailAlertsSource

BLANK = ["", "", "", ""]


def ai_cells(listing, criteria, settings) -> list:
    """Analyst, then Messenger. Returns the 4 new columns for one listing."""
    try:
        review = review_listing(listing, settings, criteria.max_rent_per_week)
        if review is None:
            return BLANK
        draft = ""
        if review.score >= settings.draft_min_score:
            draft = draft_enquiry(listing, review, settings)
        return [review.clean_address, review.score, review.summary, draft]
    except anthropic.APIError as e:
        print(f"AI step failed: {type(e).__name__}")  # no listing details in public logs
        return BLANK


def run():
    criteria = load_criteria()
    settings = load_ai_settings()
    listings = GmailAlertsSource().get_listings(criteria)
    matching = [l for l in listings if matches(l, criteria)]

    ws = open_sheet()
    seen = existing_ids(ws)
    new = []
    for listing in matching:
        if listing.id not in seen:
            new.append(listing)
            seen.add(listing.id)

    rows = []
    for i, listing in enumerate(new):
        cells = ai_cells(listing, criteria, settings) if i < settings.max_reviews_per_run else BLANK
        row = listing.to_row() + cells
        if cells[3]:
            row[10] = "Draft ready"  # the status column
        rows.append(row)
    save_rows(ws, rows)

    drafted = sum(1 for r in rows if r[-1])
    print(f"Fetched {len(listings)}, matched {len(matching)}, added {len(new)} new, "
          f"drafted {drafted}")


if __name__ == "__main__":
    run()