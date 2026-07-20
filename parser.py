import re


AREA_PATTERN = re.compile(
    r"(\d{1,3}(?:[.,]\d+)?)\s*m²",
    re.IGNORECASE,
)


def extract_areas(text: str) -> list[float]:
    matches = AREA_PATTERN.findall(text)

    areas: list[float] = []

    for match in matches:
        area = float(match.replace(",", "."))

        # Reject implausible apartment sizes.
        if 5 <= area <= 500:
            areas.append(area)

    return areas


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