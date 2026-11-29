"""Frame pacing: converts real time into whole simulation ticks (no pygame)."""

from enum import IntEnum, StrEnum

TICKS_PER_SECOND = 2.0
MAX_FRAME_SECONDS = 0.25
MAX_TICKS_PER_FRAME = 240


class Speed(IntEnum):
    PAUSED = 0
    X1 = 1
    X2 = 2
    X4 = 4

    @property
    def label(self) -> str:
        return "paused" if self is Speed.PAUSED else f"x{int(self)}"


class Command(StrEnum):
    ADMIT = "ADMIT"
    DISCHARGE = "DISCHARGE"
    TOGGLE_PAUSE = "TOGGLE_PAUSE"
    SET_X1 = "SET_X1"
    SET_X2 = "SET_X2"
    SET_X4 = "SET_X4"


_SPEED_BY_COMMAND = {
    Command.SET_X1: Speed.X1,
    Command.SET_X2: Speed.X2,
    Command.SET_X4: Speed.X4,
}


class SpeedController:
    """Applies pause toggles and speed commands, remembering the prior speed."""

    def __init__(self, speed: Speed = Speed.X1) -> None:
        self._speed = Speed(speed)
        self._resume = self._speed

    @property
    def speed(self) -> Speed:
        return self._speed

    @property
    def multiplier(self) -> int:
        return int(self._speed)

    def apply(self, command: Command) -> None:
        if command is Command.TOGGLE_PAUSE:
            if self._speed is Speed.PAUSED:
                self._speed = self._resume
            else:
                self._resume = self._speed
                self._speed = Speed.PAUSED
        elif command in _SPEED_BY_COMMAND:
            self._speed = self._resume = _SPEED_BY_COMMAND[command]


class TickAccumulator:
    """Banks fractional ticks and drops any surplus beyond the frame cap."""

    def __init__(
        self,
        tps: float = TICKS_PER_SECOND,
        max_frame_seconds: float = MAX_FRAME_SECONDS,
        max_ticks_per_frame: int = MAX_TICKS_PER_FRAME,
    ) -> None:
        self._tps = tps
        self._max_frame_seconds = max_frame_seconds
        self._max_ticks_per_frame = max_ticks_per_frame
        self._carry = 0.0

    def advance(self, real_dt: float, speed: Speed) -> int:
        multiplier = int(speed)
        if multiplier <= 0:
            return 0
        self._carry += min(real_dt, self._max_frame_seconds) * multiplier * self._tps
        ticks = int(self._carry)
        self._carry -= ticks
        if ticks > self._max_ticks_per_frame:
            ticks = self._max_ticks_per_frame
            self._carry = 0.0
        return ticks
