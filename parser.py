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


def count_area_buckets(
    areas: list[float],
    limits: list[float],
) -> dict[str, int]:
    bucket_names = [f"Up to {limits[0]:g} m²"]

    for lower, upper in zip(limits, limits[1:]):
        bucket_names.append(
            f"{lower:g} – {upper:g} m²"
        )

    bucket_names.append(f"Over {limits[-1]:g} m²")

    buckets = {
        bucket_name: 0
        for bucket_name in bucket_names
    }

    for area in areas:
        for index, limit in enumerate(limits):
            if area <= limit:
                buckets[bucket_names[index]] += 1
                break
        else:
            buckets[bucket_names[-1]] += 1

    return buckets