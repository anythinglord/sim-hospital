from dataclasses import dataclass, field
from random import Random

MIN_HEALTH = 1
MAX_HEALTH = 100


@dataclass
class Patient:
    id: int
    health: int


@dataclass
class Hospital:
    """FIFO queue of patients; the list order is the admission order."""

    patients: list[Patient] = field(default_factory=list)
    _next_id: int = field(default=1, init=False)

    def admit(self, rng: Random) -> Patient:
        patient = Patient(id=self._next_id, health=rng.randint(MIN_HEALTH, MAX_HEALTH))
        self._next_id += 1
        self.patients.append(patient)
        return patient

    def discharge(self) -> Patient | None:
        if not self.patients:
            return None
        return self.patients.pop(0)

    @property
    def waiting_count(self) -> int:
        return len(self.patients)
