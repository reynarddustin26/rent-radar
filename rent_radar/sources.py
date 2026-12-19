import json
from .models import Listing, parse_weekly_rent
import hashlib, re
from bs4 import BeautifulSoup
from .gmail import fetch_alert_emails

class SampleSource:
    """Reads fake listings from a JSON file, for building and testing."""

    def __init__(self, path: str = "samples/sample_listings.json"):
        self.path = path

    def get_listings(self, criteria) -> list[Listing]:
        with open(self.path, encoding="utf-8") as f:
            raw = json.load(f)
        return [Listing(**item, weekly_rent=parse_weekly_rent(item["price_text"]))
                for item in raw]

PRICE_RE = re.compile(r"^\$[\d,]+.*(week|pw)", re.I)


def _num(pattern: str, text: str) -> int:
    match = re.search(pattern, text, re.I)
    return int(match.group(1)) if match else 0


def parse_domain_alert(html: str) -> list[Listing]:
    soup = BeautifulSoup(html, "html.parser")
    links = {}
    for a in soup.find_all("a", href=True):
        text = " ".join(a.get_text(" ", strip=True).split())
        if text:
            links.setdefault(text, a["href"])

    lines = [" ".join(l.split()) for l in soup.get_text("\n").splitlines()]
    lines = [l for l in lines if l]

    listings = []
    for i, line in enumerate(lines):
        if not PRICE_RE.match(line):
            continue
        # the address is the next line with a comma ("8/15 Lusty St, Wolli Creek")
        address, start = None, i + 1
        for j in range(i + 1, min(i + 5, len(lines))):
            if "," in lines[j] and not PRICE_RE.match(lines[j]):
                address, start = lines[j], j + 1
                break
        if not address:
            continue
        # beds/baths/cars sit between the address and the next price
        window = []
        for nxt in lines[start:start + 10]:
            if PRICE_RE.match(nxt):
                break
            window.append(nxt)
        details = " ".join(window)

        key = re.sub(r"[^a-z0-9]", "", address.lower())
        listings.append(Listing(
            id="domain-" + hashlib.md5(key.encode()).hexdigest()[:10],
            source="domain-alert",
            address=address,
            suburb=address.rsplit(",", 1)[-1].strip(),
            price_text=line,
            weekly_rent=parse_weekly_rent(line),
            bedrooms=_num(r"(\d+)\s*beds?\b", details),
            bathrooms=_num(r"(\d+)\s*baths?\b", details),
            parking=_num(r"(\d+)\s*cars?\b", details),
            url=links.get(address, ""),
        ))
    return listings


class GmailAlertsSource:
    """Real listings from portal alert emails in Gmail."""

    def __init__(self, query: str = "label:rent-alerts newer_than:7d"):
        self.query = query

    def get_listings(self, criteria) -> list[Listing]:
        listings = []
        for email in fetch_alert_emails(self.query):
            if "domain.com.au" in email["from"]:
                listings.extend(parse_domain_alert(email["html"]))
        return listings