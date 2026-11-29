import argparse
from collections.abc import Sequence

from sim_hospital.headless import format_report, run


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="sim_hospital")
    parser.add_argument(
        "--headless",
        action="store_true",
        help="run without opening a window and print a report",
    )
    parser.add_argument("--ticks", type=int, default=0, help="steps to simulate")
    parser.add_argument("--seed", type=int, default=0, help="deterministic seed")
    parser.add_argument("--admit", type=int, default=0, help="patients to admit")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Headless runner entry point; falls back to the pygame view."""
    args = _parse_args(argv)
    if args.headless:
        report = run(ticks=args.ticks, seed=args.seed, admit=args.admit)
        print(format_report(report))
        return 0

    from sim_hospital.adapters.pygame_view.app import main as run_gui

    return run_gui()


if __name__ == "__main__":
    raise SystemExit(main())
