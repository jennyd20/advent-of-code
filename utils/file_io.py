"""File I/O helpers for loading Advent of Code sample and puzzle inputs."""

import inspect
from pathlib import Path

DEFAULT_INPUT_FOLDER = "input"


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
    """Return the contents of a file and a label describing its origin. By
    default, load up the personalized puzzle input."""
    caller_file = resolve_caller_file(caller_file)
    input_dir = Path(caller_file).resolve().parent / DEFAULT_INPUT_FOLDER
    day_prefix = Path(caller_file).stem  # e.g., "day06" from "day06.py"

    filename = (
        get_sample_input_name(day_prefix, sample_num)
        if sample_num is not None
        else get_input_name(day_prefix)
    )

    data = (
        (input_dir / filename).read_text(encoding="utf-8").rstrip("\r\n").splitlines()
    )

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
