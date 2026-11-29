import subprocess
import sys
from pathlib import Path

from sim_hospital.headless import RunReport, format_report, run

ROOT = Path(__file__).resolve().parents[1]


def test_run_reports_simulated_time_and_elapsed() -> None:
    report = run(480, seed=1)

    assert report == RunReport(
        ticks=480,
        seed=1,
        sim_time="Day 1 16:00",
        elapsed_minutes=480,
        patients=0,
    )


def test_run_with_admissions_is_repeatable() -> None:
    first = run(0, seed=1, admit=3)
    second = run(0, seed=1, admit=3)

    assert first == second
    assert first.patients == 3
    assert first.elapsed_minutes == 0


def test_run_without_ticks_or_admissions_keeps_the_starting_stamp() -> None:
    report = run(0, seed=0)

    assert report.sim_time == "Day 1 08:00"
    assert report.patients == 0


def test_format_report_renders_one_line_per_field() -> None:
    report = RunReport(
        ticks=480,
        seed=1,
        sim_time="Day 1 16:00",
        elapsed_minutes=480,
        patients=0,
    )

    assert format_report(report) == (
        "ticks: 480\n"
        "seed: 1\n"
        "sim_time: Day 1 16:00\n"
        "elapsed_minutes: 480\n"
        "patients: 0"
    )


def test_format_report_reflects_other_values() -> None:
    report = run(120, seed=9, admit=2)

    assert format_report(report) == (
        "ticks: 120\n"
        "seed: 9\n"
        "sim_time: Day 1 10:00\n"
        "elapsed_minutes: 120\n"
        "patients: 2"
    )


def _cli_env() -> dict[str, str]:
    return {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"}


def test_cli_headless_prints_the_report_and_exits_zero() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "sim_hospital",
            "--headless",
            "--ticks",
            "120",
            "--seed",
            "3",
            "--admit",
            "2",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "ticks: 120" in result.stdout
    assert "seed: 3" in result.stdout
    assert "sim_time: Day 1 10:00" in result.stdout
    assert "patients: 2" in result.stdout


def test_cli_headless_never_imports_pygame() -> None:
    script = (
        "import sys\n"
        "from sim_hospital.__main__ import main\n"
        "rc = main(['--headless', '--ticks', '10'])\n"
        "print(f'rc={rc}')\n"
        "print(f'pygame_loaded={\"pygame\" in sys.modules}')\n"
    )

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "rc=0" in result.stdout
    assert "pygame_loaded=False" in result.stdout
