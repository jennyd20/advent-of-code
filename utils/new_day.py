"""Scaffold a new Advent of Code day and fetch puzzle input."""

# Written with help from Google AI Assistant

import argparse
from datetime import datetime
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from string import Template
import link_inputs as link

ROOT = Path(__file__).parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


TEMPLATE_NAME = "solution.py.template"
LINK_SCRIPT = "link-inputs.ps1"
INPUT_FOLDER = "input"
ENV_FILE = ".env"


def get_sample_input_name(day_prefix: str, num: int | str = 1):
    """Definitive name of the sample input file."""
    return f"{day_prefix}_sample{num}.txt"


def get_input_name(day_prefix):
    """Definitive name of the input file."""
    return f"{day_prefix}_input.txt"


def main() -> None:
    """Parse CLI arguments, create files/junctions, and open in VS Code."""
    args = parse_args()

    # Set up year folder and link <year>/input -> inputs-repo/<year>
    year_dir = ROOT / str(args.year)
    input_dir = year_dir / INPUT_FOLDER
    year_dir.mkdir(parents=True, exist_ok=True)
    link.main()
    input_dir.mkdir(parents=True, exist_ok=True)

    # Ensure <year>/input is migrated and linked to inputs-repo/<year>
    link_inputs()

    # Set the prefix for the day's files
    day_prefix = f"day{args.day:02d}"

    # Create the solution and input files
    files = create_files(args, year_dir, input_dir, day_prefix)

    # Open the solution and sample input files in VS Code
    if code_bin := shutil.which("code"):
        subprocess.run([code_bin, *(str(f) for f in files)], check=False)


def parse_args():
    """Parse the arguments."""
    now = datetime.now()
    parser = argparse.ArgumentParser(description="Scaffold an Advent of Code day.")
    parser.add_argument(
        "day", type=int, nargs="?", default=now.day, help="Puzzle day (1-25)"
    )
    parser.add_argument("-y", "--year", type=int, default=now.year, help="Puzzle year")
    return parser.parse_args()


def link_inputs():
    """Ensure <year>/input is migrated and linked to inputs-repo/<year>."""
    link_script = ROOT / LINK_SCRIPT
    if link_script.exists():
        subprocess.run(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(link_script)],
            check=False,
        )


def create_files(args, year_dir, input_dir, day_prefix):
    """Create the solution file, file for the sample input, and file for personal input."""

    sample_input_file = input_dir / get_sample_input_name(day_prefix, 1)
    input_file = input_dir / get_input_name(day_prefix)
    solution_file = year_dir / f"{day_prefix}.py"

    # Create the personal input file and attempt to pull the info from the
    # Advent of Code website
    if not input_file.exists() or input_file.stat().st_size == 0:
        fetch_input_from_website(args.year, args.day, input_file)
    else:
        print(f"Input already exists -> {input_file.relative_to(ROOT)}")

    # Create an empty sample input file
    sample_input_file.touch(exist_ok=True)

    # Create a solution file using the template
    solution_file = get_or_create_solution_file(solution_file, args, day_prefix)

    return solution_file, sample_input_file, input_file


def get_or_create_solution_file(solution_file: Path, args, day_prefix) -> Path:
    """Returns the existing solution file if it exists, or create a new one
    from file from the template."""
    if solution_file.exists():
        print(f"Skipped -> {solution_file.relative_to(ROOT)} (already exists)")
        return solution_file

    template_file = Path(__file__).parent / TEMPLATE_NAME
    template = Template(template_file.read_text(encoding="utf-8"))
    sample_prefix = get_sample_input_name(day_prefix)
    sample_suffix = "{sample_num}"
    solution_file.write_text(
        template.substitute(
            year=args.year,
            day=args.day,
            sample_prefix=sample_prefix,
            sample_suffix=sample_suffix,
            input_name=get_input_name(day_prefix),
        ),
        encoding="utf-8",
    )
    print(f"Created -> {solution_file.relative_to(ROOT)}")
    return solution_file


def load_session() -> str | None:
    """Read AOC_SESSION from environment variables or a local .env file."""
    if env_val := os.getenv("AOC_SESSION"):
        return env_val.strip()
    env_file = ROOT / ENV_FILE
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("AOC_SESSION="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def fetch_input_from_website(year: int, day: int, dest: Path) -> None:
    """Download puzzle input from adventofcode.com using AOC_SESSION."""
    session = load_session()
    if not session:
        print("No AOC_SESSION found in .env — created empty input file.")
        dest.touch(exist_ok=True)
        return

    url = f"https://adventofcode.com/{year}/day/{day}/input"
    req = urllib.request.Request(
        url,
        headers={
            "Cookie": f"session={session}",
            "User-Agent": "https://github.com/jennyd20/advent-of-code personal script",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            dest.write_text(resp.read().decode("utf-8"), encoding="utf-8")
        print(f"Fetched input -> {dest.relative_to(ROOT)}")
    except urllib.error.HTTPError as e:
        print(
            f"Could not fetch input (HTTP {e.code}: {e.reason}) — created empty file."
        )
        dest.touch(exist_ok=True)


if __name__ == "__main__":
    main()
