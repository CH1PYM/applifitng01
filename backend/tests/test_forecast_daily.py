from datetime import UTC, date, datetime, timedelta

from weather_api.forecast.daily import ForecastSlot, summarise_by_local_day

PRAGUE_WINTER = timedelta(hours=1)


def slot(at: str, temp: float, *, icon: str = "04d", pop: float = 0.0) -> ForecastSlot:
    return ForecastSlot(
        at=datetime.fromisoformat(at).replace(tzinfo=UTC),
        temp=temp,
        description=f"conditions {icon}",
        icon=icon,
        precipitation_probability=pop,
    )


def test_groups_by_the_citys_local_day_not_utc():
    # 23:00 UTC is already midnight in Prague, so it belongs to the next local day.
    days = summarise_by_local_day(
        [slot("2026-12-15T21:00", 5), slot("2026-12-15T23:00", -2)],
        PRAGUE_WINTER,
    )

    assert [(d.date, d.temp_min, d.temp_max) for d in days] == [
        (date(2026, 12, 15), 5, 5),
        (date(2026, 12, 16), -2, -2),
    ]


def test_daily_min_max_come_from_all_slots_of_the_day():
    days = summarise_by_local_day(
        [slot("2026-12-16T02:00", 1.5), slot("2026-12-16T11:00", 7.25), slot("2026-12-16T20:00", -0.5)],
        PRAGUE_WINTER,
    )

    assert (days[0].temp_min, days[0].temp_max) == (-0.5, 7.25)


def test_conditions_come_from_the_slot_closest_to_local_noon():
    days = summarise_by_local_day(
        [slot("2026-12-16T05:00", 0, icon="01n"), slot("2026-12-16T11:00", 0, icon="10d"), slot("2026-12-16T17:00", 0)],
        PRAGUE_WINTER,
    )

    assert days[0].icon == "10d"
    assert days[0].description == "conditions 10d"


def test_precipitation_probability_is_the_days_highest():
    days = summarise_by_local_day(
        [slot("2026-12-16T08:00", 0, pop=0.2), slot("2026-12-16T14:00", 0, pop=0.85), slot("2026-12-16T20:00", 0)],
        PRAGUE_WINTER,
    )

    assert days[0].precipitation_probability == 0.85


def test_keeps_at_most_five_days_in_order_even_from_unsorted_slots():
    slots = [slot(f"2026-12-{d}T12:00", d) for d in (20, 15, 17, 16, 19, 18)]

    days = summarise_by_local_day(slots, PRAGUE_WINTER)

    assert [d.date.day for d in days] == [15, 16, 17, 18, 19]


def test_no_slots_means_no_days():
    assert summarise_by_local_day([], PRAGUE_WINTER) == []
