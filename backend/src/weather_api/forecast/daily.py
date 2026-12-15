from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from weather_api.forecast.schemas import DailyForecast
from weather_api.weather.schemas import CityRef

MAX_DAYS = 5


@dataclass(frozen=True)
class ForecastSlot:
    """One 3-hour step of the provider's forecast."""

    at: datetime  # timezone-aware
    temp: float
    description: str
    icon: str
    precipitation_probability: float


@dataclass(frozen=True)
class ThreeHourlyForecast:
    """The provider's forecast as it comes, before we summarise it per day."""

    city: CityRef
    utc_offset: timedelta
    slots: list[ForecastSlot]


def summarise_by_local_day(
    slots: Sequence[ForecastSlot], utc_offset: timedelta, *, max_days: int = MAX_DAYS
) -> list[DailyForecast]:
    """Group slots into the City's local calendar days and summarise each one.

    The provider has no free daily forecast, so min/max come from the 3-hourly temperatures
    (the slots' own `temp_min`/`temp_max` describe spread across the city, not the day).
    """
    tz = timezone(utc_offset)
    by_day: dict[date, list[ForecastSlot]] = {}
    for slot in sorted(slots, key=lambda s: s.at):
        by_day.setdefault(slot.at.astimezone(tz).date(), []).append(slot)

    days = []
    for day, day_slots in list(by_day.items())[:max_days]:
        noon = datetime.combine(day, time(12), tz)
        typical = min(day_slots, key=lambda s: abs(s.at - noon))
        days.append(
            DailyForecast(
                date=day,
                temp_min=min(s.temp for s in day_slots),
                temp_max=max(s.temp for s in day_slots),
                description=typical.description,
                icon=typical.icon,
                precipitation_probability=max(s.precipitation_probability for s in day_slots),
            )
        )
    return days
