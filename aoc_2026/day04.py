#!/usr/bin/env python3
"""
Advent of Code 2026 - Day 4
https://adventofcode.com/2026/day/4
"""

from utils.aoc_helpers import get_data, solve_samples


# ==============================================================================
# MAIN SOLVER
# ==============================================================================
def solve(
    problem_part: int, data: list[str], data_label: str | None = None
) -> int | str:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {problem_part} ({data_label})...")
    if problem_part == 1:
        return part1(data)
    # In part 2, the input is one long string.
    return num_instructions("".join(data))


# ==============================================================================
# PART 1
# ==============================================================================
def part1(data: list | str) -> int | str:
    """Solution for part 1."""
    debug_print()
    return sum(num_instructions(i) for i in data)


def num_instructions(line: str) -> int:
    """Get the minimum number of characters (instructions) needed to print the
    line when that sequence is repeated."""
    # Find the smallest repeating substring starting at the first character
    debug_print(f"Input: {line}")
    instructions = ""
    for idx, new_color in enumerate(line):
        instructions += new_color
        if check_instructions(instructions, line[idx + 1 :]):
            debug_print(f"Success with {instructions=}")
            return len(instructions)
    raise ValueError(
        "There's a bug here: for some reason the whole string isn't a subset of itself..."
    )


def check_instructions(instructions: str, barcode: str) -> bool:
    """See if the repeated instructions forms the string to check."""
    debug_print(f"\nChecking {instructions=} against {barcode=}")
    for barcode_idx, barcode_color in enumerate(barcode):
        debug_print(f"{barcode_idx=}, {barcode_color=}")
        instruction_idx = barcode_idx % len(instructions)
        instruction_color = instructions[instruction_idx]
        # In the case the colors do not match, check if either is illegible. If
        # the barcode is illegible, it is a match by default. If the instruction
        # is illegible, update it to match the barcode and keep going. Only fail
        # if neither of those conditions are true.
        if instruction_color != barcode_color:
            if instruction_color == ILLEGIBLE:
                debug_print(
                    "-- Instruction is illegible, update it with the barcode match"
                )
                instructions = (
                    instructions[:instruction_idx]
                    + barcode_color
                    + instructions[instruction_idx + 1 :]
                )
                continue
            if barcode_color == ILLEGIBLE:
                continue
            debug_print("-- This instruction was not a match")
            return False
    return True


# ==============================================================================
# PART 2
# ==============================================================================
def part2(data: list | str) -> int | str:
    """Solution for part 2."""
    _ = data
    return 0


# ==============================================================================
# SCRIPT EXECUTION
# ==============================================================================
PROBLEM_PART = 2
ENABLE_DEBUG_PRINT = False

# Puzzle constants
BARCODE_COLORS = "roygbv"
ILLEGIBLE = "?"


def main() -> int | str | None:
    """Run the code to find the solution."""
    test_problem_samples()
    return solve(PROBLEM_PART, *get_data())


def test_problem_samples() -> None:
    """Verify the given problem examples."""
    part1_cases = {2: 3, 3: 2, 4: 5, 5: 4, 6: 1, 7: 1, 1: 16}
    part2_cases = {8: 16}
    solve_samples(solve, part1_cases, part2_cases)


def debug_print(my_str: str | None = None):
    """Print statements for debugging if enabled."""
    if ENABLE_DEBUG_PRINT:
        print(my_str)


if __name__ == "__main__":
    print(main())
