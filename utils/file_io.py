#!/usr/bin/env python3
"""File I/O helpers for loading Advent of Code sample and puzzle inputs."""

import inspect
from pathlib import Path

DEFAULT_INPUT_FOLDER = "input"


def get_day_input_dir(year_dir: Path, day_prefix: str, use_subdir: bool = True) -> Path:
    """Return the input directory for a day (<year>/input/<day> or <year>/input)."""
    base_dir = year_dir / DEFAULT_INPUT_FOLDER
    return base_dir / day_prefix if use_subdir else base_dir


def get_sample_input_name(day_prefix: str, num: int | str = 1) -> str:
    """Definitive name of the sample input file."""
    return f"{day_prefix}_sample{num}.txt"


def get_input_name(day_prefix: str) -> str:
    """Definitive name of the input file."""
    return f"{day_prefix}_input.txt"


def get_data(
    sample_num: int | None = None,
    use_label: bool = True,
    caller_file: str | Path | None = None,
) -> tuple[list[str], str]:
    """Return input data and an origin label (defaults to personalized input).
    Checks `<year>/input/<day>/` first and falls back to `<year>/input/`.
    """
    caller_file = resolve_caller_file(caller_file)
    year_dir = caller_file.parent
    day_prefix = Path(caller_file).stem  # e.g., "day06" from "day06.py"

    filename = (
        get_sample_input_name(day_prefix, sample_num)
        if sample_num is not None and sample_num > 0
        else get_input_name(day_prefix)
    )

    # data = (
    #     (input_dir / filename).read_text(encoding="utf-8").rstrip("\r\n").splitlines()
    # )

    subdir_path = get_day_input_dir(year_dir, day_prefix, use_subdir=True) / filename
    flat_path = get_day_input_dir(year_dir, day_prefix, use_subdir=False) / filename
    target_path = subdir_path if subdir_path.exists() else flat_path

    data = target_path.read_text(encoding="utf-8").rstrip("\r\n").splitlines()

    data_label = get_data_label(sample_num, use_label)

    return data, data_label


def resolve_caller_file(caller_file: str | Path | None = None) -> Path:
    """Return the caller's resolved Path, detecting it from the call stack if omitted."""
    if caller_file is not None:
        return Path(caller_file).resolve()
    # Stack: [0] resolve_caller_file, [1] get_data, [2] calling dayXX.py script
    return Path(inspect.stack()[2].filename).resolve()


def get_data_label(sample_num: int | None, use_label: bool) -> str:
    """Generate a label describing the origin of the data."""
    if not use_label:
        return ""
    return f"sample{sample_num}" if sample_num is not None else "personalized"
