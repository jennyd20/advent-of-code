"""Unit tests for utils.aoc_helpers.

Written primarily by Google AI.
"""

import functools
import runpy
from collections.abc import Callable
from pathlib import Path

import pytest

from utils.aoc_helpers import (
    PartNum,
    Solution,
    SolveFn,
    get_data,
    get_day_input_dir,
    get_input_name,
    get_sample_input_name,
    solve_samples,
)


def test_get_day_input_dir() -> None:
    year_dir = Path("/tmp/aoc_2026")
    assert get_day_input_dir(year_dir, "day01") == Path("/tmp/aoc_2026/input/day01")
    assert get_day_input_dir(year_dir, "day01", use_subdir=False) == Path(
        "/tmp/aoc_2026/input"
    )


def test_get_input_names() -> None:
    assert get_input_name("day05") == "day05_input.txt"
    assert get_sample_input_name("day05") == "day05_sample1.txt"
    assert get_sample_input_name("day05", 2) == "day05_sample2.txt"


@pytest.mark.parametrize("invalid_num", [0, -1, -5])
def test_invalid_sample_num_raises(invalid_num: int) -> None:
    with pytest.raises(ValueError, match="Sample number must be >= 1"):
        get_sample_input_name("day01", invalid_num)

    with pytest.raises(ValueError, match="Sample number must be >= 1"):
        get_data(invalid_num, caller_file="day01.py")


def test_get_data_prefers_subdir_over_flat(tmp_path: Path) -> None:
    caller = tmp_path / "day01.py"
    flat_dir = tmp_path / "input"
    sub_dir = flat_dir / "day01"
    sub_dir.mkdir(parents=True)

    (flat_dir / "day01_input.txt").write_text("flat_line\n", encoding="utf-8")
    (sub_dir / "day01_input.txt").write_text("sub_line1\nsub_line2\n", encoding="utf-8")

    data, label = get_data(caller_file=caller)
    assert data == ["sub_line1", "sub_line2"]
    assert label == "personalized"


def test_get_data_falls_back_to_flat_dir(tmp_path: Path) -> None:
    caller = tmp_path / "day02.py"
    flat_dir = tmp_path / "input"
    flat_dir.mkdir()
    (flat_dir / "day02_sample1.txt").write_text("a\nb\n", encoding="utf-8")

    data, label = get_data(sample_num=1, caller_file=caller)
    assert data == ["a", "b"]
    assert label == "sample1"


def test_get_data_resolves_caller_from_stack(tmp_path: Path) -> None:
    script = tmp_path / "day03.py"
    script.write_text(
        "from utils.aoc_helpers import get_data\nRESULT = get_data(1)\n",
        encoding="utf-8",
    )
    input_dir = tmp_path / "input" / "day03"
    input_dir.mkdir(parents=True)
    (input_dir / "day03_sample1.txt").write_text("stack_ok\n", encoding="utf-8")

    namespace = runpy.run_path(str(script))
    assert namespace["RESULT"] == (["stack_ok"], "sample1")


@pytest.mark.parametrize("test_filename", ["test_day04.py", "day04_test.py"])
def test_get_data_from_tests_folder(tmp_path: Path, test_filename: str) -> None:
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    test_caller = tests_dir / test_filename

    input_dir = tmp_path / "input" / "day04"
    input_dir.mkdir(parents=True)
    (input_dir / "day04_sample2.txt").write_text("sample_row\n", encoding="utf-8")

    data, label = get_data(sample_num=2, caller_file=test_caller)
    assert data == ["sample_row"]
    assert label == "sample2"


def test_get_data_missing_file_lists_both_paths(tmp_path: Path) -> None:
    caller = tmp_path / "day99.py"
    with pytest.raises(FileNotFoundError) as exc_info:
        get_data(sample_num=1, caller_file=caller)

    message = str(exc_info.value)
    assert "day99_sample1.txt" in message
    assert str(tmp_path / "input" / "day99") in message
    assert str(tmp_path / "input") in message


def test_solve_samples_passes_and_supports_decorators(tmp_path: Path) -> None:
    caller = tmp_path / "day06.py"
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    (input_dir / "day06_sample1.txt").write_text("10\n20\n", encoding="utf-8")
    (input_dir / "day06_sample2.txt").write_text("5\n", encoding="utf-8")

    def dummy_decorator(fn: SolveFn) -> Callable[[PartNum, list[str], str], Solution]:
        @functools.wraps(fn)
        def wrapper(part: PartNum, data: list[str], label: str) -> Solution:
            return fn(part, data, label)

        return wrapper

    @dummy_decorator
    def solve(part: PartNum, data: list[str], label: str) -> Solution:
        assert label.startswith("sample")
        nums = [int(x) for x in data]
        return sum(nums) if part == 1 else max(nums)

    solve_samples(
        solve,
        part_1={1: 30, 2: 5},
        part_2={1: 20},
        caller_file=caller,
    )


def test_solve_samples_raises_on_wrong_answer_or_none(tmp_path: Path) -> None:
    caller = tmp_path / "day07.py"
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    (input_dir / "day07_sample1.txt").write_text("123\n", encoding="utf-8")

    def solve_wrong(part: PartNum, data: list[str], label: str) -> Solution:
        return "123"

    with pytest.raises(AssertionError, match="expected 123, got '123'"):
        solve_samples(solve_wrong, part_1={1: 123}, caller_file=caller)

    def solve_unimplemented(part: PartNum, data: list[str], label: str) -> Solution:
        return None  # type: ignore[return-value]

    with pytest.raises(AssertionError, match="solve_fn returned None"):
        solve_samples(solve_unimplemented, part_2={1: 999}, caller_file=caller)
