import yaml
from pydantic import BaseModel


class Suburb(BaseModel):
    name: str
    state: str
    postcode: str


class SearchCriteria(BaseModel):
    listing_type: str = "Rent"
    suburbs: list[Suburb]
    max_rent_per_week: int
    min_bedrooms: int = 1
    min_bathrooms: int = 1
    min_parking: int = 1


def load_criteria(path: str = "config.yaml") -> SearchCriteria:
    with open(path, encoding="utf-8") as f:
        return SearchCriteria(**yaml.safe_load(f)["search"])


class AiSettings(BaseModel):
    model: str = "claude-haiku-5-5"
    priorities: str = ""
    max_reviews_per_run: int = 25
    draft_min_score: int = 70


def load_ai_settings(path: str = "config.yaml") -> AiSettings:
    with open(path, encoding="utf-8") as f:
        return AiSettings(**(yaml.safe_load(f).get("ai") or {}))
    