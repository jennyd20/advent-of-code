#!/usr/bin/env python3
"""Scaffold a new Advent of Code day and fetch puzzle input.

Creates the year and day directory structure, links `inputs-repo`, generates
a solution script from `solution.py.template`, and downloads the personalized
puzzle input when `AOC_SESSION` is configured.

Written with help from Google AI Assistant.
"""

import argparse
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from collections.abc import Iterable, Sequence
from datetime import datetime
from pathlib import Path
from string import Template

from utils import link_inputs as link
from utils.aoc_helpers import (
    get_day_input_dir,
    get_input_name,
    get_sample_input_name,
)

ROOT = Path(__file__).resolve().parents[1]
INPUTS_REPO = ROOT / "inputs-repo"
TEMPLATE_NAME = "solution.py.template"
ENV_FILE = ".env"
# Advent of Code requests automation scripts to identify themselves via User-Agent.
USER_AGENT = "https://github.com/jennyd20/advent-of-code personal script"


# ======================================================================================
# CLI & ENTRY POINT
# ======================================================================================
def main(
    argv: Sequence[str] | None = None,
    root: Path = ROOT,
    inputs_repo: Path = INPUTS_REPO,
    open_editor: bool = True,
) -> None:
    """Parse CLI arguments, scaffold puzzle files, and optionally open VS Code.

    Accepts explicit path and flag overrides so unit tests can run the full
    scaffolding workflow inside temporary directories without touching real
    repository folders or launching editor windows.

    Args:
        argv: Optional sequence of CLI arguments. Defaults to `sys.argv[1:]`
            when `None`.
        root: Repository root directory containing `aoc_<year>` folders.
        inputs_repo: Path to the private `inputs-repo` directory.
        open_editor: Whether to open generated files in VS Code upon completion.
    """
    args = parse_args(argv)
    aoc_dir, day_input_dir = prepare_directories(
        root=root,
        inputs_repo=inputs_repo,
        year=args.year,
        day=args.day,
        flat=args.flat,
    )
    files = create_day_files(
        root=root,
        aoc_dir=aoc_dir,
        input_dir=day_input_dir,
        year=args.year,
        day=args.day,
    )
    if open_editor:
        open_in_editor(files)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse and validate command-line arguments for scaffolding a puzzle day.

    Defaults `day` and `year` to the current local date so running the script
    with no arguments during December scaffolds today's puzzle immediately.

    Args:
        argv: Optional sequence of CLI arguments. Defaults to `sys.argv[1:]`
            when `None`.

    Returns:
        Parsed `argparse.Namespace` with `day`, `year`, and `flat` attributes.
    """
    now = datetime.now()
    parser = argparse.ArgumentParser(description="Scaffold an Advent of Code day.")
    parser.add_argument(
        "day",
        type=int,
        nargs="?",
        default=now.day,
        choices=range(1, 26),
        metavar="DAY",
        help="Puzzle day (1-25)",
    )
    parser.add_argument("-y", "--year", type=int, default=now.year, help="Puzzle year")
    parser.add_argument(
        "--flat",
        action="store_true",
        help=(
            "Store input files directly in aoc_<year>/input/ instead of "
            "aoc_<year>/input/dayXX/"
        ),
    )
    return parser.parse_args(argv)


# ======================================================================================
# DIRECTORY & FILE SCAFFOLDING
# ======================================================================================
def prepare_directories(
    root: Path,
    inputs_repo: Path,
    year: int,
    day: int,
    flat: bool = False,
) -> tuple[Path, Path]:
    """Ensure year directories exist, link `inputs-repo`, and return target paths.

    Creates `inputs-repo/aoc_<year>` before invoking `link.main()` so brand-new
    years are automatically linked to the private inputs repository rather than
    created as unlinked local directories.

    Args:
        root: Repository root directory.
        inputs_repo: Path to the private `inputs-repo` directory.
        year: Four-digit puzzle year (e.g., `2026`).
        day: Puzzle day (`1` through `25`).
        flat: If `True`, store inputs directly in `aoc_<year>/input/` instead of
            a `dayXX/` subdirectory.

    Returns:
        A `(aoc_dir, day_input_dir)` tuple of resolved `Path` objects.
    """
    year_name = f"aoc_{year}"
    aoc_dir = root / year_name
    aoc_dir.mkdir(parents=True, exist_ok=True)

    # Pre-create inputs-repo/<year> unless a local input awaits migration.
    if inputs_repo.is_dir() and not (aoc_dir / "input").exists():
        (inputs_repo / year_name).mkdir(exist_ok=True)
    # Pass argv=[] so link_inputs does not try to parse new_day's CLI flags.
    link.main(argv=[], root=root, inputs_repo=inputs_repo)

    day_prefix = f"day{day:02d}"
    day_input_dir = get_day_input_dir(aoc_dir, day_prefix, use_subdir=not flat)
    day_input_dir.mkdir(parents=True, exist_ok=True)
    return aoc_dir, day_input_dir


def create_day_files(
    root: Path,
    aoc_dir: Path,
    input_dir: Path,
    year: int,
    day: int,
) -> tuple[Path, Path, Path]:
    """Create solution, sample input, and personal input files for a puzzle day.

    Args:
        root: Repository root directory used for relative status output.
        aoc_dir: Year directory where `dayXX.py` will be created.
        input_dir: Target directory for sample and personalized input files.
        year: Four-digit puzzle year.
        day: Puzzle day (`1` through `25`).

    Returns:
        A `(solution_file, sample_input_file, input_file)` tuple of `Path`s.
    """
    day_prefix = f"day{day:02d}"
    sample_input_file = input_dir / get_sample_input_name(day_prefix, 1)
    input_file = input_dir / get_input_name(day_prefix)
    solution_file = aoc_dir / f"{day_prefix}.py"

    ensure_input_file(year=year, day=day, dest=input_file, root=root)
    # Always ensure at least sample 1 exists so VS Code opens it ready for pasting.
    sample_input_file.touch(exist_ok=True)
    ensure_solution_file(solution_file=solution_file, year=year, day=day, root=root)

    return solution_file, sample_input_file, input_file


def ensure_solution_file(
    solution_file: Path,
    year: int,
    day: int,
    root: Path = ROOT,
) -> Path:
    """Create a solution script from `solution.py.template` if missing.

    Never overwrites an existing solution file so re-running `new_day.py` to
    retry a failed input download will not destroy work in progress.

    Args:
        solution_file: Destination path for the generated Python script.
        year: Four-digit puzzle year substituted into `$year`.
        day: Puzzle day substituted into `$day`.
        root: Repository root directory used for relative status output.

    Returns:
        The path to the existing or newly created solution file.
    """
    if solution_file.exists():
        print(f"Skipped -> {solution_file.relative_to(root)} (already exists)")
        return solution_file

    template_file = Path(__file__).parent / TEMPLATE_NAME
    # Use string.Template ($year/$day) so Python dict braces in the template are safe.
    template = Template(template_file.read_text(encoding="utf-8"))
    solution_file.write_text(
        template.substitute(year=year, day=day),
        encoding="utf-8",
    )
    print(f"Created -> {solution_file.relative_to(root)}")
    return solution_file


# ======================================================================================
# INPUT DOWNLOAD & SESSION LOADING
# ======================================================================================
def ensure_input_file(
    year: int,
    day: int,
    dest: Path,
    root: Path = ROOT,
) -> None:
    """Ensure the personalized input file exists, downloading if missing/empty.

    Re-attempts downloading if an empty placeholder file exists from an earlier
    offline run or unlocked puzzle, but preserves any non-empty input file.

    Args:
        year: Four-digit puzzle year.
        day: Puzzle day (`1` through `25`).
        dest: Destination file path for the personalized puzzle input.
        root: Repository root directory used to locate `.env` and format logs.
    """
    if dest.exists() and dest.stat().st_size > 0:
        print(f"Input already exists -> {dest.relative_to(root)}")
        return

    session = load_session(root=root)
    if not session:
        print("No AOC_SESSION found in .env — created empty input file.")
        dest.touch(exist_ok=True)
        return

    content = download_input(year=year, day=day, session=session)
    if content is not None:
        dest.write_text(content, encoding="utf-8")
        print(f"Fetched input -> {dest.relative_to(root)}")
    else:
        dest.touch(exist_ok=True)


def load_session(root: Path = ROOT) -> str | None:
    """Read `AOC_SESSION` from environment variables or a local `.env` file.

    Checks `os.environ` first so shell-exported variables take precedence over
    `.env` without requiring third-party `python-dotenv` dependencies.

    Args:
        root: Repository root directory containing the optional `.env` file.

    Returns:
        The stripped session cookie string, or `None` if not configured.
    """
    if env_val := os.getenv("AOC_SESSION"):
        return env_val.strip()

    env_file = root / ENV_FILE
    if not env_file.exists():
        return None

    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("AOC_SESSION="):
            val = line.split("=", 1)[1].strip().strip('"').strip("'")
            return val or None
    return None


def download_input(year: int, day: int, session: str) -> str | None:
    """Fetch raw personalized puzzle input text from `adventofcode.com`.

    Catches HTTP, network, and timeout errors cleanly and returns `None` so
    callers can fall back to creating an empty placeholder file offline.

    Args:
        year: Four-digit puzzle year.
        day: Puzzle day (`1` through `25`).
        session: Authenticated Advent of Code session cookie value.

    Returns:
        Decoded UTF-8 puzzle input text on success, or `None` on request failure.
    """
    url = f"https://adventofcode.com/{year}/day/{day}/input"
    req = urllib.request.Request(
        url,
        headers={
            "Cookie": f"session={session}",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.read().decode("utf-8")
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as err:
        print(f"Could not fetch input ({err}) — created empty file.")
        return None


# ======================================================================================
# EDITOR INTEGRATION
# ======================================================================================
def open_in_editor(files: Iterable[Path]) -> None:
    """Open generated files in VS Code if the `code` CLI is on `PATH`.

    Uses `check=False` so editor exit codes do not fail the scaffolding script.

    Args:
        files: Iterable of file paths to open in VS Code.
    """
    if code_bin := shutil.which("code"):
        subprocess.run([code_bin, *(str(f) for f in files)], check=False)


if __name__ == "__main__":
    main()
