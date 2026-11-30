from dataclasses import dataclass
from random import Random

from sim_hospital.domain.clock import SimClock
from sim_hospital.domain.model import Hospital


@dataclass
class World:
    """Composition root of the pure domain."""

    clock: SimClock
    hospital: Hospital
    rng: Random
    seed: int

    @classmethod
    def create(cls, seed: int = 0, tick_minutes: int = 1) -> "World":
        return cls(
            clock=SimClock(tick_minutes=tick_minutes),
            hospital=Hospital(),
            rng=Random(seed),
            seed=seed,
        )

    def step(self) -> None:
        """Advance the simulation by exactly one tick."""
        self.clock.advance()
