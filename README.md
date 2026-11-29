# Hospital Simulation

A simple hospital simulation built with pygame.

- press 'a' to admit a patient
- press 'd' to discharge a patient
- press 'p' to pause or resume
- press '1', '2' or '4' to change the simulation speed

## Requirements

- [uv](https://docs.astral.sh/uv/) — manages the Python interpreter and dependencies

Python is pinned to 3.12 (`.python-version`, `requires-python = ">=3.12,<3.13"`).
pygame 2.6.1 has no wheel for Python 3.14 (cp314), so do not run this project with it.

## Setup

```bash
uv python install 3.12
uv sync
```

## Run

```bash
uv run python main.py
# or, equivalently:
uv run python -m sim_hospital
```

`main.py` is a thin shim over the package entry point. The view runs a
fixed-step loop: pygame owns real time, the domain only receives whole
simulated ticks, so pausing and speed changes never desync the simulation.

### Headless run

Advance the simulation without opening a window and print a deterministic
report (no pygame loaded):

```bash
uv run python -m sim_hospital --headless --ticks 480 --seed 1 --admit 3
```

`--ticks` is the number of simulated minutes (1 tick = 1 minute), `--seed`
fixes the random stream, and `--admit` pre-admits that many patients. The
report prints one `key: value` line per field.

Use `uv run`: it executes the game with the project virtualenv. A bare
`python main.py` may pick up a different system interpreter (uv does not
activate `.venv` automatically). If you prefer an activated shell:

```bash
source .venv/bin/activate
python main.py
```

## Test and lint

```bash
uv run pytest
uv run ruff check
```

The smoke test launches `main.py` headless for 3 seconds and passes only if the
process is still alive with no traceback. It never waits for exit: the game loop
runs until you close the window.

## Python 3.14 and pygame-ce

pygame 2.6.1 ships no cp314 wheel. If you must move to Python 3.14, `pygame-ce`
is a drop-in replacement (imports stay `import pygame`):

```bash
uv add pygame-ce
```

The pinned Python 3.12 setup above remains the supported path.
