import re
from dataclasses import dataclass


DETAILS_PATTERN = re.compile(
    r"(\d{1,3}(?:[.,]\d+)?)\s*m²\s*-\s*"
    r"(\d+(?:[.,]\d+)?)\s*zł/m²",
    re.IGNORECASE,
)


@dataclass
class Listing:
    area: float
    price_per_m2: float
    estimated_price: int


def extract_listings(text: str) -> list[Listing]:
    listings: list[Listing] = []

    for area_text, price_per_m2_text in DETAILS_PATTERN.findall(text):
        area = float(area_text.replace(",", "."))
        price_per_m2 = float(price_per_m2_text.replace(",", "."))

        if not 5 <= area <= 500:
            continue

        if not 500 <= price_per_m2 <= 100_000:
            continue

        listings.append(
            Listing(
                area=area,
                price_per_m2=price_per_m2,
                estimated_price=round(area * price_per_m2),
            )
        )

    return listings


def count_area_buckets(areas: list[float]) -> dict[str, int]:
    buckets = {
        "Up to 20 m²": 0,
        "20 – 40 m²": 0,
        "40 – 60 m²": 0,
        "60 – 80 m²": 0,
        "80 – 100 m²": 0,
        "Over 100 m²": 0,
    }

    for area in areas:
        if area <= 20:
            buckets["Up to 20 m²"] += 1
        elif area <= 40:
            buckets["20 – 40 m²"] += 1
        elif area <= 60:
            buckets["40 – 60 m²"] += 1
        elif area <= 80:
            buckets["60 – 80 m²"] += 1
        elif area <= 100:
            buckets["80 – 100 m²"] += 1
        else:
            buckets["Over 100 m²"] += 1

    return buckets