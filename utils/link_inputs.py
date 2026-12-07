#!/usr/bin/env python3
"""Migrates real <year>/input folders into inputs-repo/<year> and links all years."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_REPO = ROOT / "inputs-repo"
YEAR_PATTERN = re.compile(r"^\d{4}$")


def is_link_or_junction(path: Path) -> bool:
    """Return True if path is a symlink or a Windows directory junction."""
    return path.is_symlink() or path.is_junction()


def create_directory_link(link_path: Path, target_path: Path) -> None:
    """Create a directory junction on Windows or a relative symlink on POSIX."""
    if os.name == "nt":
        # mklink /J creates a directory junction without requiring admin privileges
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link_path), str(target_path)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    else:
        rel_target = os.path.relpath(target_path, start=link_path.parent)
        link_path.symlink_to(rel_target, target_is_directory=True)


def main() -> None:
    """Migrate real <year>/input folders into inputs-repo and link all year.
    directories. Exits with status code 1 if the private 'inputs-repo' directory
    is missing.
    """
    if not PRIVATE_REPO.is_dir():
        print(
            f"Error: Private repo not found at '{PRIVATE_REPO}'. "
            "Clone it into 'inputs-repo' first.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Step 1: Migrate any newly created real <year>/input folders into inputs-repo
    for item in sorted(ROOT.iterdir()):
        if item.is_dir() and YEAR_PATTERN.match(item.name):
            year = item.name
            local_input = item / "input"
            target_path = PRIVATE_REPO / year

            if local_input.exists() and not is_link_or_junction(local_input):
                if target_path.exists():
                    print(
                        f"Warning: Skipped migrating {year}/input "
                        f"(inputs-repo/{year} already exists)",
                        file=sys.stderr,
                    )
                else:
                    shutil.move(str(local_input), str(target_path))
                    print(f"Moved real folder {year}/input -> inputs-repo/{year}")

    # Step 2: Create links/junctions for every <year> folder inside inputs-repo
    for target_path in sorted(PRIVATE_REPO.iterdir()):
        if target_path.is_dir() and YEAR_PATTERN.match(target_path.name):
            year = target_path.name
            year_folder = ROOT / year
            link_path = year_folder / "input"

            year_folder.mkdir(exist_ok=True)

            if link_path.exists() or is_link_or_junction(link_path):
                print(f"Skipped {year}/input (already linked)")
            else:
                create_directory_link(link_path, target_path)
                print(f"Linked {year}/input -> inputs-repo/{year}")


if __name__ == "__main__":
    main()
