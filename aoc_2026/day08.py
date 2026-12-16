#!/usr/bin/env python3
"""Advent of Code 2026 - Day 8.

https://adventofcode.com/2026/day/8
"""

from typing import Any

from utils.aoc_helpers import get_data, solve_samples


# ======================================================================================
# MAIN SOLVER
# ======================================================================================
def solve(part: int, data: list[str], data_label: str | None = None) -> str:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {part} ({data_label})...")

    return get_password(part, *parse_data(data))


def parse_data(data: list[str]) -> tuple[str, int, int]:
    """Parse the input data.

    First line is seed, second is password start, third is password length.
    """
    seed = data[0].split(": ", 1)[1]
    password_start = int(data[1].split(": ")[1])
    password_len = int(data[2].split(": ")[1])
    return seed, password_start, password_len


def get_password(part: int, seed: str, password_start: int, password_len: int) -> str:
    """Return the password.

    Expand the string from the starting seed and extract the substring password.
    """
    if part == PART_2:
        password_start += 100000000000000

    password_idx = password_start - 1
    required_len = password_idx + password_len
    password_str = seed
    count = 1

    # TODO(@J): Find a more clever way to generate the password string - this is too
    # computationally expensive for part 2.
    while len(password_str) < required_len:
        start_idx = count - 1
        substring = password_str[start_idx : start_idx + count]
        reversed_substring = substring[::-1]
        password_str += reversed_substring
        count += 1

    return password_str[password_idx : password_idx + password_len]


# ======================================================================================
# SCRIPT_EXECUTION
# ======================================================================================
SOLVE_PART = 1
PART_2 = 2


def main() -> Any:
    """Run the code to find the solution."""
    test_problem_samples()
    return solve(SOLVE_PART, *get_data())


def test_problem_samples() -> None:
    """Verify the given problem examples."""
    part_1_cases = {1: "dceacbed"}
    part_2_cases = {1: "edebcaac"}
    solve_samples(solve, part_1_cases)  # , part_2_cases)


if __name__ == "__main__":
    print(main())
