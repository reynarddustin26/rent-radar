import os
from rent_radar.gmail import fetch_alert_emails

os.makedirs("data", exist_ok=True)
for email in fetch_alert_emails():
    print(email["from"], "|", email["subject"])
    with open(f"data/alert_{email['id']}.html", "w", encoding="utf-8") as f:
        f.write(email["html"])