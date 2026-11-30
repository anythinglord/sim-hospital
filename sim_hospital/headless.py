from dataclasses import dataclass, fields

from sim_hospital.domain.world import World


@dataclass(frozen=True)
class RunReport:
    """Immutable snapshot of a headless run."""

    ticks: int
    seed: int
    sim_time: str
    elapsed_minutes: int
    patients: int


def run(ticks: int, seed: int = 0, admit: int = 0) -> RunReport:
    """Advance a fresh seeded world by ``ticks`` steps and snapshot it."""
    world = World.create(seed=seed)
    for _ in range(admit):
        world.hospital.admit(world.rng)
    for _ in range(ticks):
        world.step()
    return RunReport(
        ticks=ticks,
        seed=seed,
        sim_time=world.clock.stamp(),
        elapsed_minutes=world.clock.elapsed_minutes,
        patients=world.hospital.waiting_count,
    )


def format_report(report: RunReport) -> str:
    """Render one ``key: value`` line per report field."""
    return "\n".join(
        f"{field.name}: {getattr(report, field.name)}" for field in fields(report)
    )
