from .config import load_criteria
from .filters import matches
from .sheet import open_sheet, save_listings
from .sources import GmailAlertsSource


def run():
    criteria = load_criteria()
    source = GmailAlertsSource()
    listings = source.get_listings(criteria)
    matching = [l for l in listings if matches(l, criteria)]
    added = save_listings(open_sheet(), matching)
    print(f"Fetched {len(listings)}, matched {len(matching)}, added {added} new")


if __name__ == "__main__":
    run()