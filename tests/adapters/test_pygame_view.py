"""Pygame adapter scenarios (spec cycles 20-21)."""

import pygame
import pytest

from sim_hospital.adapters.pygame_view import app, layout, renderer
from sim_hospital.adapters.pygame_view.input import Command, key_to_command
from sim_hospital.domain.world import World
from sim_hospital.pacing import Speed, SpeedController, TickAccumulator


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        (pygame.K_a, Command.ADMIT),
        (pygame.K_d, Command.DISCHARGE),
        (pygame.K_p, Command.TOGGLE_PAUSE),
        (pygame.K_2, Command.SET_X2),
    ],
)
def test_key_to_command_maps_the_documented_keys(key: int, expected: Command) -> None:
    event = pygame.event.Event(pygame.KEYDOWN, key=key)

    assert key_to_command(event) is expected


def test_key_to_command_ignores_unmapped_and_non_key_events() -> None:
    assert key_to_command(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_z)) is None
    assert key_to_command(pygame.event.Event(pygame.QUIT)) is None


@pytest.fixture(scope="module", autouse=True)
def _pygame_session():
    pygame.init()
    yield
    pygame.quit()


def _world_with(patients: int) -> World:
    world = World.create(seed=1)
    for _ in range(patients):
        world.hospital.admit(world.rng)
    return world


def _render(world: World, speed: Speed, font: pygame.font.Font) -> bytes:
    surface = pygame.Surface((layout.WIDTH, layout.HEIGHT))
    renderer.draw(surface, world, speed, font)
    return pygame.image.tostring(surface, "RGB")


def test_draw_is_read_only_and_paints_patient_slots() -> None:
    world = _world_with(2)
    before = (world.clock.tick, tuple(world.hospital.patients))

    surface = pygame.Surface((layout.WIDTH, layout.HEIGHT))
    renderer.draw(surface, world, Speed.X1, pygame.font.Font(None, 20))

    assert (world.clock.tick, tuple(world.hospital.patients)) == before
    for index in range(2):
        assert surface.get_at(layout.slot_for(index))[:3] == layout.PATIENT
    assert surface.get_at(layout.slot_for(2))[:3] == layout.BACKGROUND


def test_hud_renders_the_stamp_and_speed_label() -> None:
    font = pygame.font.Font(None, 20)
    world = _world_with(0)
    baseline = _render(world, Speed.X1, font)

    later = _world_with(0)
    for _ in range(90):
        later.step()

    assert _render(later, Speed.X1, font) != baseline
    assert _render(world, Speed.X4, font) != baseline


def test_apply_command_admits_and_discharges_patients() -> None:
    world = World.create(seed=1)
    controller = SpeedController()

    app.apply_command(Command.ADMIT, world, controller)
    assert world.hospital.waiting_count == 1

    app.apply_command(Command.DISCHARGE, world, controller)
    assert world.hospital.waiting_count == 0


def test_apply_command_routes_speed_commands_to_the_controller() -> None:
    world = World.create(seed=1)
    controller = SpeedController()

    app.apply_command(Command.SET_X4, world, controller)

    assert controller.multiplier == 4


def test_step_world_drives_exactly_the_accumulated_ticks() -> None:
    world = World.create(seed=1)
    accumulator = TickAccumulator(max_frame_seconds=1.0)
    controller = SpeedController()

    assert app.step_world(world, accumulator, controller, 0.5) == 1
    assert world.clock.tick == 1

    controller.apply(Command.TOGGLE_PAUSE)
    assert app.step_world(world, accumulator, controller, 0.5) == 0
    assert world.clock.tick == 1


def test_entrypoint_delegates_to_the_pygame_app(monkeypatch: pytest.MonkeyPatch) -> None:
    from sim_hospital import __main__ as entry

    monkeypatch.setattr(app, "main", lambda: 7)

    assert entry.main([]) == 7
