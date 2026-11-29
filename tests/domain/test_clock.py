import pytest

from sim_hospital.domain.clock import SimClock


def test_starts_at_day_1_0800() -> None:
    clock = SimClock()

    assert clock.tick == 0
    assert clock.elapsed_minutes == 0
    assert clock.stamp() == "Day 1 08:00"


def test_advance_adds_exactly_one_tick() -> None:
    clock = SimClock()

    clock.advance()

    assert clock.tick == 1
    assert clock.stamp() == "Day 1 08:01"


@pytest.mark.parametrize(
    ("tick", "expected"),
    [(59, "Day 1 08:59"), (60, "Day 1 09:00"), (61, "Day 1 09:01")],
)
def test_one_tick_is_one_sim_minute(tick: int, expected: str) -> None:
    assert SimClock(tick=tick).stamp() == expected


@pytest.mark.parametrize(
    ("tick", "expected"),
    [(720, "Day 1 20:00"), (1440, "Day 2 08:00"), (2880, "Day 3 08:00")],
)
def test_day_rolls_over_at_midnight_to_the_next_0800(tick: int, expected: str) -> None:
    assert SimClock(tick=tick).stamp() == expected


def test_components_are_derived_from_the_tick() -> None:
    clock = SimClock(tick=61)

    assert (clock.day, clock.hour, clock.minute) == (1, 9, 1)
    assert clock.elapsed_minutes == 61


def test_tick_minutes_scales_elapsed_and_stamp() -> None:
    clock = SimClock(tick=12, tick_minutes=5)

    assert clock.elapsed_minutes == 60
    assert clock.stamp() == "Day 1 09:00"
