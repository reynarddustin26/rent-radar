import os
import gspread
from dotenv import load_dotenv
from .models import HEADERS, Listing


def open_sheet():
    load_dotenv()
    gc = gspread.service_account(filename="credentials/service_account.json")
    return gc.open_by_key(os.environ["SHEET_ID"]).sheet1


def save_listings(ws, listings: list[Listing]) -> int:
    if ws.row_values(1) != HEADERS:
        ws.update(range_name="A1", values=[HEADERS])

    seen = set(ws.col_values(1)[1:])  # IDs already in the sheet
    new_rows = []
    for listing in listings:
        if listing.id not in seen:
            new_rows.append(listing.to_row())
            seen.add(listing.id)

    if new_rows:
        ws.append_rows(new_rows, value_input_option="USER_ENTERED")
    return len(new_rows)