#!/usr/bin/env python3
"""File I/O helpers for loading Advent of Code sample and puzzle inputs."""

import inspect
from collections.abc import Callable, Mapping
from pathlib import Path

DEFAULT_INPUT_FOLDER = "input"
DEFAULT_EXTENSION = ".txt"


# ==============================================================================
# FILE AND DIRECTORY NAMES
# ==============================================================================
def get_day_input_dir(year_dir: Path, day_prefix: str, use_subdir: bool = True) -> Path:
    """Return the input directory for a day (<year>/input/<day> or <year>/input)."""
    base_dir = year_dir / DEFAULT_INPUT_FOLDER
    return base_dir / day_prefix if use_subdir else base_dir


def get_sample_input_name(day_prefix: str, num: int | str = 1) -> str:
    """Definitive name of the sample input file."""
    return f"{day_prefix}_sample{num}{DEFAULT_EXTENSION}"


def get_input_name(day_prefix: str) -> str:
    """Definitive name of the input file."""
    return f"{day_prefix}_input{DEFAULT_EXTENSION}"


# ==============================================================================
# FILE IO
# ==============================================================================
# def get_data(
#     sample_num: int | None = None,
#     use_label: bool = True,
#     caller_file: str | Path | None = None,
# ) -> tuple[list[str], str]:
#     """Return input data and an origin label (defaults to personalized input).
#     Checks `<year>/input/<day>/` first and falls back to `<year>/input/`.
#     """
#     caller_file = resolve_caller_file(caller_file)
#     year_dir = caller_file.parent
#     day_prefix = Path(caller_file).stem  # e.g., "day06" from "day06.py"

#     filename = (
#         get_sample_input_name(day_prefix, sample_num)
#         if sample_num is not None and sample_num > 0
#         else get_input_name(day_prefix)
#     )

#     # data = (
#     #     (input_dir / filename).read_text(encoding="utf-8").rstrip("\r\n").splitlines()
#     # )

#     subdir_path = get_day_input_dir(year_dir, day_prefix, use_subdir=True) / filename
#     flat_path = get_day_input_dir(year_dir, day_prefix, use_subdir=False) / filename
#     target_path = subdir_path if subdir_path.exists() else flat_path

#     data = target_path.read_text(encoding="utf-8").rstrip("\r\n").splitlines()

#     data_label = get_data_label(sample_num, use_label)

#     return data, data_label


def get_data(
    sample_num: int | None = None,
    use_label: bool = True,
    caller_file: str | Path | None = None,
) -> tuple[list[str], str]:
    """Return input data and an origin label (defaults to personalized input).
    Checks `<year>/input/<day>/` first and falls back to `<year>/input/`.
    """
    resolved_caller = resolve_caller_file(caller_file)
    year_dir = resolved_caller.parent
    day_prefix = resolved_caller.stem

    filename = (
        get_sample_input_name(day_prefix, sample_num)
        if sample_num is not None and sample_num > 0
        else get_input_name(day_prefix)
    )

    subdir_path = get_day_input_dir(year_dir, day_prefix, use_subdir=True) / filename
    flat_path = get_day_input_dir(year_dir, day_prefix, use_subdir=False) / filename
    target_path = subdir_path if subdir_path.exists() else flat_path

    data = target_path.read_text(encoding="utf-8").rstrip("\r\n").splitlines()
    data_label = get_data_label(sample_num, use_label)

    return data, data_label


def resolve_caller_file(caller_file: str | Path | None = None) -> Path:
    """Return the caller's resolved Path, walking up the stack if omitted."""
    if caller_file is not None:
        return Path(caller_file).resolve()

    helper_path = Path(__file__).resolve()
    for frame_info in inspect.stack():
        frame_path = Path(frame_info.filename).resolve()
        if frame_path != helper_path:
            return frame_path

    raise RuntimeError("Could not resolve caller file outside helper module.")


def get_data_label(sample_num: int | None, use_label: bool) -> str:
    """Generate a label describing the origin of the data."""
    if not use_label:
        return ""
    return f"sample{sample_num}" if sample_num is not None else "personalized"


# ==============================================================================
# TESTING
# ==============================================================================
def solve_samples(
    solve_fn: Callable[[int, list[str], str], int | str],
    part1_samples: Mapping[int, int | str] | None = None,
    part2_samples: Mapping[int, int | str] | None = None,
) -> None:
    """Validate sample test cases for Part 1 and Part 2."""
    if part1_samples:
        verify_day_examples(solve_fn, 1, part1_samples)
    if part2_samples:
        verify_day_examples(solve_fn, 2, part2_samples)


def verify_day_examples(
    solve_fn: Callable[[int, list[str], str], int | str],
    part_num: int,
    test_cases: Mapping[int, int | str],
) -> None:
    """Compare expected outputs against problem samples."""
    caller_file = inspect.getfile(solve_fn)
    for sample_input, expected in test_cases.items():
        actual = solve_fn(
            part_num, *get_data(sample_input, use_label=True, caller_file=caller_file)
        )
        assert (
            actual == expected
        ), f"Sample {sample_input}; expected {expected}, got {actual}"
