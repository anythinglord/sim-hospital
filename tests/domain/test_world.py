import random

from sim_hospital.domain.world import World


def test_create_wires_clock_hospital_and_seeded_rng() -> None:
    world = World.create(seed=7, tick_minutes=2)

    assert world.seed == 7
    assert world.clock.tick == 0
    assert world.clock.tick_minutes == 2
    assert world.hospital.waiting_count == 0
    assert isinstance(world.rng, random.Random)


def test_step_advances_exactly_one_tick() -> None:
    world = World.create()

    for _ in range(5):
        world.step()
    assert world.clock.tick == 5

    world.step()
    assert world.clock.tick == 6


def test_stepping_advances_simulated_time() -> None:
    world = World.create()

    for _ in range(60):
        world.step()

    assert world.clock.stamp() == "Day 1 09:00"


def _admitted(seed: int, count: int = 5) -> list[tuple[int, int]]:
    world = World.create(seed=seed)
    for _ in range(count):
        world.hospital.admit(world.rng)
    return [(patient.id, patient.health) for patient in world.hospital.patients]


def test_same_seed_and_admissions_are_deterministic() -> None:
    first = _admitted(seed=1)
    second = _admitted(seed=1)

    assert first == second
    assert [patient_id for patient_id, _ in first] == [1, 2, 3, 4, 5]


def test_different_seed_produces_different_healths() -> None:
    assert _admitted(seed=1) != _admitted(seed=2)
