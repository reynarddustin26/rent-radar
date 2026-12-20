import os
import gspread
from dotenv import load_dotenv
from .models import HEADERS


def open_sheet():
    load_dotenv()
    gc = gspread.service_account(filename="credentials/service_account.json")
    return gc.open_by_key(os.environ["SHEET_ID"]).sheet1


def existing_ids(ws) -> set[str]:
    if ws.row_values(1) != HEADERS:
        ws.update(range_name="A1", values=[HEADERS])
    return set(ws.col_values(1)[1:])


def save_rows(ws, rows: list[list]) -> None:
    if rows:
        ws.append_rows(rows, value_input_option="USER_ENTERED")