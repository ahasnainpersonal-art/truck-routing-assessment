"""Resolve origin-local departure input and route-point time zones."""

from datetime import datetime, timedelta, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

from timezonefinder import TimezoneFinder


class InvalidDepartureTime(ValueError):
    pass


@lru_cache(maxsize=1)
def _finder() -> TimezoneFinder:
    return TimezoneFinder(in_memory=True)


@lru_cache(maxsize=8192)
def _zone_for_rounded_point(lat: float, lon: float) -> str | None:
    return _finder().timezone_at(lat=lat, lng=lon)


def timezone_name(lat: float, lon: float, fallback: str | None = None) -> str | None:
    zone = _zone_for_rounded_point(round(lat, 3), round(lon, 3))
    return zone or fallback


def resolve_departure(
    departure: datetime,
    origin_tz: str,
    *,
    now: datetime | None = None,
    max_lead_days: int = 10,
) -> datetime:
    """Return UTC. Naive inputs mean origin-local time; DST overlaps choose fold 0."""
    zone = ZoneInfo(origin_tz)
    if departure.tzinfo is None or departure.utcoffset() is None:
        localized = departure.replace(tzinfo=zone, fold=0)
        round_trip = localized.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
        if round_trip != departure:
            raise InvalidDepartureTime(
                f"That local departure time does not exist in {origin_tz} because of a clock change."
            )
        resolved = localized
    else:
        resolved = departure

    departure_utc = resolved.astimezone(timezone.utc)
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    if departure_utc < current - timedelta(hours=1):
        raise InvalidDepartureTime("Departure must be within the last hour or in the future.")
    if departure_utc > current + timedelta(days=max_lead_days):
        raise InvalidDepartureTime(
            f"Departure must be within the next {max_lead_days} days."
        )
    return departure_utc