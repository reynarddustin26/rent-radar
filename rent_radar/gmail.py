import email
import imaplib
import os
from email.header import decode_header, make_header

from dotenv import load_dotenv


def _decode(value: str) -> str:
    return str(make_header(decode_header(value or "")))


def _html_from(msg) -> str:
    for part in msg.walk():
        if part.get_content_type() == "text/html":
            charset = part.get_content_charset() or "utf-8"
            return part.get_payload(decode=True).decode(charset, "ignore")
    return ""


def fetch_alert_emails(query: str = "newer_than:7d", label: str = "rent-alerts") -> list[dict]:
    load_dotenv()
    imap = imaplib.IMAP4_SSL("imap.gmail.com")
    imap.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
    imap.select(f'"{label}"', readonly=True)  # a Gmail label is an IMAP folder
    _, data = imap.search(None, "X-GM-RAW", f'"{query}"')  # Gmail search syntax

    emails = []
    for num in data[0].split():
        _, msg_data = imap.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        emails.append({"id": num.decode(), "from": _decode(msg.get("From")),
                       "subject": _decode(msg.get("Subject")), "html": _html_from(msg)})
    imap.logout()
    return emails