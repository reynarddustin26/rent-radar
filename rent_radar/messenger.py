from .analyst import FALLBACK, Review, client, listing_text
from .config import AiSettings
from .models import Listing

SYSTEM = """You are the Messenger in Rent Radar. Write a short, polite rental enquiry
that the renter will paste into the listing's enquiry form on domain.com.au.

- 60 to 100 words, friendly Australian English, no subject line.
- Ask whether it is still available and when the next inspection is.
- Mention one specific detail from the listing so it doesn't read like a template.
- Use the placeholders [NAME] and [PHONE] for the renter's details. Never invent them.
- Don't promise anything about income, references or move-in dates.

Return only the message text."""


def draft_enquiry(listing: Listing, review: Review, settings: AiSettings) -> str:
    response = client().beta.messages.create(
        model=settings.model,
        max_tokens=4000,
        system=SYSTEM,
        messages=[{"role": "user", "content":
                   f"Listing:\nAddress: {review.clean_address}\n"
                   f"{listing_text(listing, 0).rsplit(chr(10), 1)[0]}\n\n"
                   f"Analyst notes: {review.summary}"}],
        **FALLBACK,
    )
    if response.stop_reason == "refusal":
        return ""
    return "".join(b.text for b in response.content if b.type == "text").strip()