"""Pacing engine scenarios (spec cycles 14-18)."""

import pytest

from sim_hospital.pacing import (
    MAX_TICKS_PER_FRAME,
    Command,
    Speed,
    SpeedController,
    TickAccumulator,
)


def test_accumulator_carries_fractional_ticks() -> None:
    accumulator = TickAccumulator()

    assert accumulator.advance(0.3, Speed.X1) == 0
    assert accumulator.advance(0.3, Speed.X1) == 1


def test_fractional_carry_survives_many_small_frames() -> None:
    accumulator = TickAccumulator()

    assert [accumulator.advance(0.125, Speed.X2) for _ in range(2)] == [0, 1]


def test_a_single_tick_fires_once_then_waits_for_more_fractional_time() -> None:
    accumulator = TickAccumulator()

    assert [accumulator.advance(0.3, Speed.X1) for _ in range(3)] == [0, 1, 0]


@pytest.mark.parametrize(("speed", "expected"), [(Speed.X1, 1), (Speed.X2, 2), (Speed.X4, 4)])
def test_speed_scales_ticks_linearly(speed: Speed, expected: int) -> None:
    accumulator = TickAccumulator(max_frame_seconds=1.0)

    assert accumulator.advance(0.5, speed) == expected


def test_pause_returns_zero_and_banks_nothing() -> None:
    accumulator = TickAccumulator()

    assert accumulator.advance(10.0, Speed.PAUSED) == 0
    assert accumulator.advance(0.3, Speed.X1) == 0
    assert accumulator.advance(0.3, Speed.X1) == 1


def test_long_frames_are_clamped_instead_of_spiralling() -> None:
    accumulator = TickAccumulator()

    assert accumulator.advance(10.0, Speed.X1) == 0
    assert accumulator.advance(10.0, Speed.X4) == 2


def test_surplus_beyond_the_frame_cap_is_dropped_not_banked() -> None:
    accumulator = TickAccumulator(tps=2000.0)

    assert accumulator.advance(0.25, Speed.X1) == MAX_TICKS_PER_FRAME
    assert accumulator.advance(0.0005, Speed.X1) == 1


def test_frame_cap_drops_a_fractional_pre_carry_too() -> None:
    accumulator = TickAccumulator(tps=2000.0)

    assert [
        accumulator.advance(0.000375, Speed.X1),
        accumulator.advance(0.13, Speed.X1),
        accumulator.advance(0.000375, Speed.X1),
    ] == [0, MAX_TICKS_PER_FRAME, 0]


def test_pause_then_resume_restores_the_previous_speed() -> None:
    controller = SpeedController()

    controller.apply(Command.SET_X2)
    controller.apply(Command.TOGGLE_PAUSE)
    paused = controller.multiplier
    controller.apply(Command.TOGGLE_PAUSE)

    assert paused == 0
    assert controller.multiplier == 2


@pytest.mark.parametrize(
    ("command", "expected"), [(Command.SET_X1, 1), (Command.SET_X4, 4)]
)
def test_speed_commands_set_the_multiplier(command: Command, expected: int) -> None:
    controller = SpeedController()

    controller.apply(command)

    assert controller.multiplier == expected


def test_speed_label_matches_the_spec_hud_text() -> None:
    assert Speed.PAUSED.label == "paused"
    assert Speed.X4.label == "x4"
