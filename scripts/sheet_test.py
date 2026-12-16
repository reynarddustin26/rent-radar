import os
import gspread
from dotenv import load_dotenv

load_dotenv()
gc = gspread.service_account(filename="credentials/service_account.json")
sheet = gc.open_by_key(os.environ["SHEET_ID"]).sheet1
sheet.append_row(["listing_id", "address", "beds", "price", "status"])
print("Row added")