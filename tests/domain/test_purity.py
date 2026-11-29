import ast
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOMAIN_DIR = ROOT / "sim_hospital" / "domain"

_GUARD = textwrap.dedent(
    """
    import importlib
    import pkgutil
    import sys

    sys.path.insert(0, {root!r})
    sys.modules["pygame"] = None

    package = importlib.import_module({module!r})
    path = getattr(package, "__path__", None)
    if path is not None:
        for found in pkgutil.walk_packages(path, package.__name__ + "."):
            importlib.import_module(found.name)
    """
)


def _run_guard(module: str, root: Path) -> subprocess.CompletedProcess[str]:
    code = _GUARD.format(root=str(root), module=module)
    return subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=False,
    )


def _write_package(root: Path, name: str, inner_source: str) -> None:
    package = root / name
    package.mkdir()
    (package / "__init__.py").write_text("")
    (package / "inner.py").write_text(inner_source)


def test_domain_imports_cleanly_with_pygame_blocked() -> None:
    result = _run_guard("sim_hospital.domain", ROOT)

    assert result.returncode == 0, result.stderr


def test_headless_imports_cleanly_with_pygame_blocked() -> None:
    result = _run_guard("sim_hospital.headless", ROOT)

    assert result.returncode == 0, result.stderr


def test_entrypoint_imports_cleanly_with_pygame_blocked() -> None:
    result = _run_guard("sim_hospital.__main__", ROOT)

    assert result.returncode == 0, result.stderr


def test_pacing_imports_cleanly_with_pygame_blocked() -> None:
    result = _run_guard("sim_hospital.pacing", ROOT)

    assert result.returncode == 0, result.stderr


def test_layout_imports_cleanly_with_pygame_blocked() -> None:
    result = _run_guard("sim_hospital.adapters.pygame_view.layout", ROOT)

    assert result.returncode == 0, result.stderr


def test_guard_rejects_a_transitive_pygame_import(tmp_path: Path) -> None:
    _write_package(tmp_path, "leaky_domain", "import pygame\n")

    result = _run_guard("leaky_domain", tmp_path)

    assert result.returncode != 0
    assert "pygame" in result.stderr


def _imports_time(node: ast.AST) -> bool:
    if isinstance(node, ast.Import):
        return any(alias.name.split(".")[0] == "time" for alias in node.names)
    if isinstance(node, ast.ImportFrom):
        return (node.module or "").split(".")[0] == "time"
    return False


def _time_imports(paths: list[Path]) -> list[tuple[Path, int]]:
    offenders: list[tuple[Path, int]] = []
    for path in paths:
        tree = ast.parse(path.read_text(), filename=str(path))
        for node in ast.walk(tree):
            if _imports_time(node):
                offenders.append((path, node.lineno))
    return offenders


def test_time_scan_flags_wall_clock_imports(tmp_path: Path) -> None:
    offending = tmp_path / "offending.py"
    offending.write_text("import time\nfrom time import perf_counter\n")
    clean = tmp_path / "clean.py"
    clean.write_text("import math\n")

    offenders = _time_imports([offending, clean])

    assert [path for path, _ in offenders] == [offending, offending]
    assert [line for _, line in offenders] == [1, 2]


def test_domain_does_not_import_wall_clock_time() -> None:
    assert _time_imports(sorted(DOMAIN_DIR.rglob("*.py"))) == []


def test_ruff_bans_pygame_outside_the_adapter(tmp_path: Path) -> None:
    probe = tmp_path / "probe.py"
    probe.write_text("import pygame\n")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "ruff",
            "check",
            "--config",
            str(ROOT / "pyproject.toml"),
            "--output-format",
            "concise",
            str(probe),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "TID251" in result.stdout
