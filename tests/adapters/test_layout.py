"""Layout scenarios (spec cycle 20): slots stay inside the walls."""

from sim_hospital.adapters.pygame_view.layout import (
    HEIGHT,
    RADIUS,
    WALL_THICKNESS,
    WALLS,
    WIDTH,
    slot_for,
)


def test_every_slot_is_fully_inside_the_walls() -> None:
    lo_x, hi_x = WALL_THICKNESS + RADIUS, WIDTH - WALL_THICKNESS - RADIUS
    lo_y, hi_y = WALL_THICKNESS + RADIUS, HEIGHT - WALL_THICKNESS - RADIUS

    for index in range(31):
        x, y = slot_for(index)
        assert lo_x <= x <= hi_x, (index, x)
        assert lo_y <= y <= hi_y, (index, y)


def test_slots_follow_the_grid_and_do_not_collide() -> None:
    assert slot_for(0) == (60, 100)
    assert slot_for(8) == (60, 200)
    assert len({slot_for(index) for index in range(31)}) == 31
    assert len(WALLS) == 4
