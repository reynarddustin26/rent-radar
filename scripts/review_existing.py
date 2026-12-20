from rent_radar.config import load_ai_settings, load_criteria
from rent_radar.main import ai_cells
from rent_radar.models import Listing
from rent_radar.sheet import existing_ids, open_sheet

criteria = load_criteria()
settings = load_ai_settings()
ws = open_sheet()
existing_ids(ws)  # makes sure the header row is up to date

done = 0
for n, r in enumerate(ws.get_all_records(), start=2):  # row 1 is the header
    if r["score"] != "" or done >= settings.max_reviews_per_run:
        continue
    listing = Listing(id=r["listing_id"], source=r["source"], address=r["address"],
                      suburb=r["suburb"], price_text=str(r["price"]),
                      weekly_rent=r["weekly_rent"] or None, bedrooms=r["beds"],
                      bathrooms=r["baths"], parking=r["parking"], url=r["url"])
    cells = ai_cells(listing, criteria, settings)
    ws.update(range_name=f"L{n}:O{n}", values=[cells])
    if cells[3]:
        ws.update(range_name=f"K{n}", values=[["Draft ready"]])
    done += 1

print(f"Reviewed {done} listings")