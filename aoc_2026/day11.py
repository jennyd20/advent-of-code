#!/usr/bin/env python3
"""Advent of Code 2026 - Day 11.

https://adventofcode.com/2026/day/11
"""

import operator
import re
from collections.abc import Callable
from typing import Any

from utils.aoc_helpers import get_data, solve_samples


# ======================================================================================
# MAIN SOLVER
# ======================================================================================
def solve(part: int, data: list[str], data_label: str | None = None) -> int | str:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {part} ({data_label})...")

    instructions = [accumulator_instruction(line) for line in data]
    if part == 1:
        return part_1(instructions)
    return part_2(instructions)


class accumulator_instruction:
    """Represent an accumulator instruction."""
    raw_string: str
    op: Callable[[int, int], int]
    op_first: str
    op_second: str
    conditional_op: Callable[[int, int], bool] | None = None
    conditional_op_first: str | None = None
    conditional_op_second: str | None = None

    def __init__(self, raw_data: str):
        """Create a new accumulator instruction."""
        match = re.match(r"acc = (.+) ([+-]) (.+)", raw_data)
        if not match:
            raise ValueError(f"Invalid instruction: {raw_data}")
        left, symbol, right = match.groups()

        self.op_first = left
        self.op = operator.add if symbol == "+" else operator.sub

        right_val, has_if, condition = right.partition(" if ")
        self.op_second = right_val

        # This is the conditional case
        if has_if:
            conditional_match = re.match(r"(.+) ([<>]) (.+)", condition)

            if not conditional_match:
                raise ValueError(f"Invalid condition: {condition}")

            conditional_left, conditional_symbol, conditional_right = (
                conditional_match.groups()
            )
            self.conditional_op = (
                operator.lt if conditional_symbol == "<" else operator.gt
            )
            self.conditional_op_first = conditional_left
            self.conditional_op_second = conditional_right

    def apply_instruction(self, accumulator: int) -> int:
        """Apply the instruction to the accumulator value.
        
        If there's a conditional, ensure it is true before running the instruction.
        """
        if self.conditional_op is not None:
            if not self.conditional_op(
                self._get_int(accumulator, self.conditional_op_first),
                self._get_int(accumulator, self.conditional_op_second),
            ):
                return accumulator

        # Apply the operation
        op_first_int = self._get_int(accumulator, self.op_first)
        op_second_int = self._get_int(accumulator, self.op_second)
        return self.op(op_first_int, op_second_int)

    @staticmethod
    def _get_int(accumulator: int, input: str) -> int:
        return accumulator if input == "acc" else int(input)


# ======================================================================================
# PART 1
# ======================================================================================
def part_1(instructions: list[accumulator_instruction]) -> int | str:
    """Solution for part 1.

    Return the location for an item ID.
    """
    acc = STARTING_VALUE
    for i in instructions:
        acc = i.apply_instruction(acc)
    return acc


# ======================================================================================
# PART 2
# ======================================================================================
def part_2(data: list | str) -> int | str:
    """Solution for part 2.

    Return the item ids for a location.
    """
    _ = data
    return 0


# ======================================================================================
# SCRIPT EXECUTION
# ======================================================================================
SOLVE_PART = 2
STARTING_VALUE = 2026


def main() -> Any:
    """Run the code to find the solution."""
    test_problem_samples()
    return solve(SOLVE_PART, *get_data())


def test_problem_samples() -> None:
    """Verify the given problem examples."""
    part_1_cases = {1: 3545}
    part_2_cases = {1: 40}
    solve_samples(solve, part_1_cases, part_2_cases)


if __name__ == "__main__":
    print(main())
