import base64
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
TOKEN_PATH = "credentials/gmail_token.json"


def gmail_service():
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials/oauth_client.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def html_body(payload) -> str:
    """Find the HTML part of an email, however deeply it is nested."""
    data = payload.get("body", {}).get("data")
    if payload.get("mimeType") == "text/html" and data:
        return base64.urlsafe_b64decode(data).decode("utf-8", "ignore")
    for part in payload.get("parts", []):
        html = html_body(part)
        if html:
            return html
    return ""


def fetch_alert_emails(query="label:rent-alerts newer_than:7d") -> list[dict]:
    service = gmail_service()
    result = service.users().messages().list(userId="me", q=query).execute()
    emails = []
    for m in result.get("messages", []):
        msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
        headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
        emails.append({"id": m["id"], "from": headers.get("From", ""),
                       "subject": headers.get("Subject", ""), "html": html_body(msg["payload"])})
    return emails