from dataclasses import replace

from app.payments.base import Package

PACKAGES: dict[str, Package] = {
    "rolls_5": Package(code="rolls_5", stars=50, rolls=5),
    "rolls_15": Package(code="rolls_15", stars=120, rolls=15),
    "unlimited_30d": Package(code="unlimited_30d", stars=250, unlimited_days=30),
}

PACKAGE_ORDER = ("rolls_5", "rolls_15", "unlimited_30d")

_stars_override: dict[str, int] = {}


def set_stars_override(mapping: dict[str, int]) -> None:
    global _stars_override
    _stars_override = dict(mapping)


def get_package(code: str) -> Package | None:
    base = PACKAGES.get(code)
    if base is None:
        return None
    stars = _stars_override.get(code, base.stars)
    if stars == base.stars:
        return base
    return replace(base, stars=stars)


def parse_payload(payload: str) -> tuple[str, int] | None:
    try:
        code, raw_user_id = payload.split(":", 1)
        return code, int(raw_user_id)
    except (ValueError, AttributeError):
        return None


def make_payload(package_code: str, user_id: int) -> str:
    return f"{package_code}:{user_id}"
