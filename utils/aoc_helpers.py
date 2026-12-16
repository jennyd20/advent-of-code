"""Advent of Code helper methods.

Name generation, file I/O, testing, etc.
"""

import inspect
import os
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Literal

__all__ = [
    "PartNum",
    "Solution",
    "SolveFn",
    "get_data",
    "get_day_input_dir",
    "get_input_name",
    "get_sample_input_name",
    "solve_samples",
]

DEFAULT_INPUT_FOLDER = "input"
DEFAULT_EXTENSION = ".txt"

type PartNum = Literal[1, 2]
type Solution = int | str | tuple | None
type SolveFn = Callable[[PartNum, list[str], str], Solution]


# ======================================================================================
# FILE AND DIRECTORY NAMES
# ======================================================================================
def get_day_input_dir(
    year_dir: str | os.PathLike[str], day_prefix: str, use_subdir: bool = True
) -> Path:
    """Return the directory path where puzzle inputs for a day are stored.

    Supports both per-day subdirectories (`<year>/input/<day>`) for keeping
    multiple sample files organized and a flat input folder (`<year>/input`).

    Args:
        year_dir: Path to the year directory (e.g., `aoc_2026`).
        day_prefix: Stem identifying the puzzle day (e.g., `"day01"`).
        use_subdir: Whether to nest inputs under a `<day_prefix>` folder.

    Returns:
        The resolved `Path` to the target input directory.
    """
    base_dir = Path(year_dir) / DEFAULT_INPUT_FOLDER
    return base_dir / day_prefix if use_subdir else base_dir


def get_sample_input_name(day_prefix: str, sample_num: int = 1) -> str:
    """Return the canonical filename for a numbered sample input.

    Args:
        day_prefix: Stem identifying the puzzle day (e.g., `"day01"`).
        sample_num: 1-based index of the sample input.

    Returns:
        Filename formatted as `<day_prefix>_sample<sample_num>.txt`.

    Raises:
        ValueError: If `sample_num` is less than 1.
    """
    _validate_sample_num(sample_num)
    return f"{day_prefix}_sample{sample_num}{DEFAULT_EXTENSION}"


def get_input_name(day_prefix: str) -> str:
    """Return the canonical filename for the personalized puzzle input.

    Args:
        day_prefix: Stem identifying the puzzle day (e.g., `"day01"`).

    Returns:
        Filename formatted as `<day_prefix>_input.txt`.
    """
    return f"{day_prefix}_input{DEFAULT_EXTENSION}"


# ======================================================================================
# FILE IO
# ======================================================================================
def get_data(
    sample_num: int | None = None,
    caller_file: str | os.PathLike[str] | None = None,
) -> tuple[list[str], str]:
    """Load puzzle input lines and an origin label for the calling day.

    Checks `<year>/input/<day>/` first so days with multiple sample files can
    stay isolated, then falls back to `<year>/input/`. If invoked from a test
    file inside a `tests/` directory (`test_<day>.py` or `<day>_test.py`),
    automatically resolves up to the parent year folder and strips the test
    affixes. Includes a human-readable label identifying the loaded input source.

    Args:
        sample_num: 1-based sample number to load, or `None` to load the
            personalized puzzle input.
        caller_file: Explicit path to the solution or test file. When `None`,
            inferred automatically from the call stack.

    Returns:
        A `(lines, label)` tuple where `lines` is the file split into lines
        without trailing line breaks, and `label` is `"sample<N>"` or
        `"personalized"`.

    Raises:
        ValueError: If `sample_num` is provided and less than 1.
        FileNotFoundError: If the target file does not exist in either the
            day subdirectory or the flat input directory.
    """
    _validate_sample_num(sample_num)
    resolved_caller = _resolve_caller_file(caller_file)
    year_dir = (
        resolved_caller.parent.parent
        if resolved_caller.parent.name == "tests"
        else resolved_caller.parent
    )
    day_prefix = resolved_caller.stem.removeprefix("test_").removesuffix("_test")

    filename = (
        get_sample_input_name(day_prefix, sample_num)
        if sample_num is not None
        else get_input_name(day_prefix)
    )

    subdir_path = get_day_input_dir(year_dir, day_prefix, use_subdir=True) / filename
    flat_path = get_day_input_dir(year_dir, day_prefix, use_subdir=False) / filename
    target_path = subdir_path if subdir_path.exists() else flat_path
    if not target_path.exists():
        raise FileNotFoundError(
            f"Input file '{filename}' not found in '{subdir_path.parent}' or "
            f"'{flat_path.parent}'."
        )

    data = target_path.read_text(encoding="utf-8").splitlines()
    data_label = f"sample{sample_num}" if sample_num is not None else "personalized"

    return data, data_label


def _resolve_caller_file(caller_file: str | os.PathLike[str] | None = None) -> Path:
    """Return the resolved path of the file that invoked the helper.

    In VS Code, using "Run Python File" or "Debug Python File" sets the working
    directory to the workspace root rather than an individual year folder.
    Walking `inspect.stack()` lets daily scripts locate their inputs regardless
    of where Python was launched. Synthetic frames (such as `<string>` or
    `<stdin>`) are skipped so interactive sessions do not resolve to bogus paths.

    Args:
        caller_file: Explicit path override, returned immediately if provided.

    Returns:
        The resolved `Path` of the first frame outside this helper module.

    Raises:
        RuntimeError: If no external file frame can be found on the call stack.
    """
    if caller_file is not None:
        return Path(caller_file).resolve()

    helper_path = Path(__file__).resolve()
    for frame_info in inspect.stack():
        if frame_info.filename.startswith("<"):
            continue
        frame_path = Path(frame_info.filename).resolve()
        if frame_path != helper_path:
            return frame_path

    raise RuntimeError("Could not resolve caller file outside helper module.")


def _validate_sample_num(sample_num: int | None) -> None:
    """Ensure `sample_num` is a valid 1-based index when provided.

    Prevents `0` or negative numbers from silently falling back to loading the
    personalized puzzle input instead of raising an error.

    Args:
        sample_num: Sample number to validate, or `None`.

    Raises:
        ValueError: If `sample_num` is not `None` and is less than 1.
    """
    if sample_num is not None and sample_num < 1:
        raise ValueError(f"Sample number must be >= 1, got {sample_num}")


# ======================================================================================
# TESTING
# ======================================================================================
def solve_samples(
    solve_fn: SolveFn,
    part_1: Mapping[int, Solution] | None = None,
    part_2: Mapping[int, Solution] | None = None,
    caller_file: str | os.PathLike[str] | None = None,
) -> None:
    """Run and assert expected outputs for Part 1 and Part 2 sample inputs.

    Args:
        solve_fn: Daily solver function accepting `(part, data, label)`.
        part_1: Optional mapping of `{sample_num: expected_answer}` for Part 1.
        part_2: Optional mapping of `{sample_num: expected_answer}` for Part 2.
        caller_file: Optional path override used to locate sample files instead
            of inspecting `solve_fn.__code__`.
    """
    if part_1:
        _verify_samples(solve_fn, 1, part_1, caller_file)
    if part_2:
        _verify_samples(solve_fn, 2, part_2, caller_file)


def _verify_samples(
    solve_fn: SolveFn,
    part_num: PartNum,
    samples: Mapping[int, Solution],
    caller_file: str | os.PathLike[str] | None = None,
) -> None:
    """Execute `solve_fn` against each sample case and raise on mismatch.

    Unwraps `solve_fn` via `inspect.unwrap` before resolving its file path so
    decorators (such as `@cache` or timing wrappers) do not redirect input
    lookups to the decorator's module. Uses explicit `AssertionError` raises
    rather than `assert` statements so checks still run under `python -O`.

    Args:
        solve_fn: Daily solver function accepting `(part, data, label)`.
        part_num: Puzzle part (`1` or `2`).
        samples: Mapping of `{sample_num: expected_answer}` to verify.
        caller_file: Optional path override for locating sample input files.

    Raises:
        AssertionError: If `solve_fn` returns `None` or a value unequal to the
            expected answer.
    """
    resolved_caller = caller_file or inspect.getfile(inspect.unwrap(solve_fn))
    for sample_num, expected in samples.items():
        actual = solve_fn(
            part_num,
            *get_data(sample_num, caller_file=resolved_caller),
        )
        if actual is None:
            raise AssertionError(
                f"Part {part_num}, sample {sample_num}: solve_fn returned None"
            )
        if actual != expected:
            raise AssertionError(
                f"Part {part_num}, sample {sample_num}: expected {expected!r}"
                f", got {actual!r}"
            )
