#!/usr/bin/env python3
"""Migrate real `aoc_<year>/input` folders into `inputs-repo` and link all years.

Moves unlinked local `aoc_<year>/input` directories into the private
`inputs-repo` repository and replaces them with Windows directory junctions or
POSIX relative symbolic links.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS_REPO = ROOT / "inputs-repo"
AOC_DIR_PATTERN = re.compile(r"^aoc_\d{4}$")


def iter_aoc_dirs(base_dir: Path) -> Iterator[Path]:
    """Yield sorted subdirectories in `base_dir` matching `aoc_<year>`.

    Args:
        base_dir: Parent directory to scan for `aoc_<year>` folders.

    Yields:
        Resolved `Path` objects for each matching subdirectory, sorted by name.
    """
    if not base_dir.is_dir():
        return
    for entry in sorted(base_dir.iterdir()):
        if entry.is_dir() and AOC_DIR_PATTERN.match(entry.name):
            yield entry


def is_link_or_junction(path: Path) -> bool:
    """Return `True` if `path` is a symlink or a Windows directory junction.

    Args:
        path: Filesystem path to inspect.

    Returns:
        `True` if `path` is a symbolic link or Windows junction, `False`
        otherwise.
    """
    return path.is_symlink() or path.is_junction()


def remove_directory_link(link_path: Path) -> None:
    """Remove an existing symlink or Windows junction without deleting target.

    Uses `rmdir` on Windows so directory junctions are unlinked cleanly
    without recursing into the target directory's contents.

    Args:
        link_path: Path to the symlink or Windows directory junction to remove.

    Raises:
        subprocess.CalledProcessError: If `cmd /c rmdir` fails on Windows.
        OSError: If unlinking the symlink fails on POSIX.
    """
    if os.name == "nt" and link_path.is_junction():
        # rmdir removes a Windows junction safely without recursing into target.
        subprocess.run(
            ["cmd", "/c", "rmdir", str(link_path)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    else:
        link_path.unlink()


def create_directory_link(link_path: Path, target_path: Path) -> None:
    """Create a directory junction on Windows or a relative symlink on POSIX.

    Uses `mklink /J` on Windows because directory junctions do not require
    administrator privileges or Developer Mode, and relative symlinks on POSIX
    so links remain valid if the repository is moved on disk.

    Args:
        link_path: Destination path where the link or junction will be created.
        target_path: Existing target directory that `link_path` will point to.

    Raises:
        subprocess.CalledProcessError: If `cmd /c mklink /J` fails on Windows.
        OSError: If creating the symbolic link fails on POSIX.
    """
    if os.name == "nt":
        # Directory junctions work without admin rights or Developer Mode.
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link_path), str(target_path)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    else:
        # Relative symlinks keep the repo portable if moved on disk.
        rel_target = os.path.relpath(target_path, start=link_path.parent)
        link_path.symlink_to(rel_target, target_is_directory=True)


def migrate_local_inputs(
    root: Path = ROOT,
    inputs_repo: Path = INPUTS_REPO,
    dry_run: bool = False,
) -> None:
    """Move unlinked local `aoc_<year>/input` folders into `inputs-repo`.

    Skips directories that are already symlinks or junctions, and refuses to
    overwrite an existing `inputs-repo/aoc_<year>` folder so conflicting files
    are never nested or lost.

    Args:
        root: Repository root directory containing `aoc_<year>` folders.
        inputs_repo: Path to the private `inputs-repo` directory.
        dry_run: If `True`, log planned moves without modifying the filesystem.
    """
    prefix = "[DRY RUN] " if dry_run else ""

    for aoc_dir in iter_aoc_dirs(root):
        local_input = aoc_dir / "input"
        target_path = inputs_repo / aoc_dir.name

        if not local_input.exists() or is_link_or_junction(local_input):
            continue

        # Avoid nesting input/ inside an existing inputs-repo/aoc_<year> dir.
        if target_path.exists():
            print(
                f"Warning: Skipped migrating {aoc_dir.name}/input "
                f"(inputs-repo/{aoc_dir.name} already exists)",
                file=sys.stderr,
            )
            continue

        if not dry_run:
            shutil.move(str(local_input), str(target_path))
        print(
            f"{prefix}Moved real folder {aoc_dir.name}/input "
            f"-> inputs-repo/{aoc_dir.name}"
        )


def link_repo_inputs(
    root: Path = ROOT,
    inputs_repo: Path = INPUTS_REPO,
    dry_run: bool = False,
    force: bool = False,
) -> None:
    """Ensure every `inputs-repo/aoc_<year>` dir is linked at `aoc_<year>/input`.

    Creates missing `aoc_<year>` parent folders in `root` as needed. Never
    deletes a real unmigrated directory at `aoc_<year>/input`, even when
    `force=True`.

    Args:
        root: Repository root directory where `aoc_<year>/input` links live.
        inputs_repo: Path to the private `inputs-repo` directory.
        dry_run: If `True`, log planned link actions without modifying disk.
        force: If `True`, remove and recreate existing symlinks or junctions.
    """
    prefix = "[DRY RUN] " if dry_run else ""

    for target_path in iter_aoc_dirs(inputs_repo):
        aoc_dir = root / target_path.name
        link_path = aoc_dir / "input"

        if not dry_run:
            aoc_dir.mkdir(exist_ok=True)

        if is_link_or_junction(link_path):
            if not force:
                print(f"Skipped {aoc_dir.name}/input (already linked)")
                continue

            if not dry_run:
                remove_directory_link(link_path)
                create_directory_link(link_path, target_path)
            print(
                f"{prefix}Relinked {aoc_dir.name}/input -> inputs-repo/{aoc_dir.name}"
            )
            continue

        if link_path.exists():
            print(
                f"Warning: Skipped {aoc_dir.name}/input "
                "(real directory exists; merge manually)",
                file=sys.stderr,
            )
            continue

        if not dry_run:
            create_directory_link(link_path, target_path)
        print(f"{prefix}Linked {aoc_dir.name}/input -> inputs-repo/{aoc_dir.name}")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments for migrating and linking puzzle inputs.

    Args:
        argv: Optional sequence of CLI arguments. Defaults to `sys.argv[1:]`
            when `None`.

    Returns:
        Parsed `argparse.Namespace` with `dry_run` and `force` boolean flags.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Migrate real aoc_<year>/input folders into inputs-repo and link all years."
        )
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview migrations and links without modifying the filesystem.",
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Remove and recreate existing symlinks or junctions.",
    )
    return parser.parse_args(argv)


def main(
    argv: Sequence[str] | None = None,
    root: Path = ROOT,
    inputs_repo: Path = INPUTS_REPO,
) -> None:
    """Validate `inputs-repo` presence, migrate new inputs, and link all years.

    Args:
        argv: Optional sequence of CLI arguments. Defaults to `sys.argv[1:]`
            when `None`.
        root: Repository root directory containing `aoc_<year>` folders.
        inputs_repo: Path to the private `inputs-repo` directory.

    Raises:
        SystemExit: Exits with status code `1` if `inputs_repo` does not exist.
    """
    args = parse_args(argv)

    if not inputs_repo.is_dir():
        print(
            f"Error: Private repo not found at '{inputs_repo}'. "
            "Clone it into 'inputs-repo' first.",
            file=sys.stderr,
        )
        sys.exit(1)

    migrate_local_inputs(root=root, inputs_repo=inputs_repo, dry_run=args.dry_run)
    link_repo_inputs(
        root=root,
        inputs_repo=inputs_repo,
        dry_run=args.dry_run,
        force=args.force,
    )


if __name__ == "__main__":
    main()
