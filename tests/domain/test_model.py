import random

from sim_hospital.domain.model import Hospital


class _StubRng:
    def __init__(self, value: int) -> None:
        self.value = value
        self.calls: list[tuple[int, int]] = []

    def randint(self, low: int, high: int) -> int:
        self.calls.append((low, high))
        return self.value


def test_admit_assigns_monotonic_ids_and_health_in_range() -> None:
    hospital = Hospital()
    rng = random.Random(1)

    admitted = [hospital.admit(rng) for _ in range(3)]

    assert [patient.id for patient in admitted] == [1, 2, 3]
    assert all(1 <= patient.health <= 100 for patient in admitted)
    assert hospital.waiting_count == 3


def test_admit_draws_health_from_the_injected_rng() -> None:
    hospital = Hospital()
    rng = _StubRng(value=42)

    patient = hospital.admit(rng)

    assert (patient.id, patient.health) == (1, 42)
    assert rng.calls == [(1, 100)]


def test_discharge_is_first_in_first_out() -> None:
    hospital = Hospital()
    rng = _StubRng(value=50)
    first, second, third = [hospital.admit(rng) for _ in range(3)]

    assert hospital.discharge() is first
    assert hospital.discharge() is second
    assert hospital.discharge() is third


def test_discharge_on_empty_hospital_returns_none() -> None:
    assert Hospital().discharge() is None


def test_waiting_count_tracks_the_queue() -> None:
    hospital = Hospital()
    rng = _StubRng(value=50)

    hospital.admit(rng)
    hospital.admit(rng)
    assert hospital.waiting_count == 2

    hospital.discharge()
    assert hospital.waiting_count == 1

    hospital.discharge()
    assert hospital.waiting_count == 0
