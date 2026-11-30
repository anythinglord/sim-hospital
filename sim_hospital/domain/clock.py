from dataclasses import dataclass

MINUTES_PER_HOUR = 60
MINUTES_PER_DAY = 24 * MINUTES_PER_HOUR


@dataclass
class SimClock:
    """Simulated time where one tick equals ``tick_minutes`` simulated minutes.

    Only ``tick`` is stored; day, hour and minute are always derived so the
    clock can never drift out of sync with itself.
    """

    tick: int = 0
    tick_minutes: int = 1
    start_day: int = 1
    start_hour: int = 8

    def advance(self) -> None:
        self.tick += 1

    @property
    def elapsed_minutes(self) -> int:
        return self.tick * self.tick_minutes

    @property
    def day(self) -> int:
        return self.start_day + self.elapsed_minutes // MINUTES_PER_DAY

    @property
    def hour(self) -> int:
        minutes = self.start_hour * MINUTES_PER_HOUR + self.elapsed_minutes
        return (minutes % MINUTES_PER_DAY) // MINUTES_PER_HOUR

    @property
    def minute(self) -> int:
        return self.elapsed_minutes % MINUTES_PER_HOUR

    def stamp(self) -> str:
        return f"Day {self.day} {self.hour:02d}:{self.minute:02d}"
