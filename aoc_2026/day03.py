#!/usr/bin/env python3
"""
Advent of Code 2026 - Day 3
https://adventofcode.com/2026/day/3
"""

from utils.aoc_helpers import get_data, solve_samples
from utils.grid import Grid, Position, Direction


# ==============================================================================
# MAIN SOLVER
# ==============================================================================
def solve(
    problem_part: int, data: list[str], data_label: str | None = None
) -> int | str:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {problem_part} ({data_label})...")

    data_grid = Grid.create_from_input(data)

    total_squares = 0
    for i in data_grid:
        total_squares += count_valid_squares(i, data_grid, problem_part)
    return total_squares


def count_valid_squares(pos: Position, data_grid: Grid, problem_part: int) -> int:
    """Count the number of squares (of any size) starting with this position as
    the top-left corner, where each square's corner is a tree."""
    # Find the maximum size of square that can be created from this point before
    # running over the edge of the grid.
    total_squares = 0
    max_col = min(data_grid.max_rows - pos.row, data_grid.max_cols - pos.col)
    total_squares = sum(
        is_orthogonal_square(pos, i, data_grid) for i in range(1, max_col)
    )
    # If in part two, also include rotated squares.
    if problem_part == 2:
        total_squares += sum(is_rotated_square(pos, data_grid) for i in range(1, 1))
    return total_squares


# ==============================================================================
# PART 1 - only count orthogonal squares.
# ==============================================================================
def is_orthogonal_square(pos: Position, size: int, data_grid: Grid) -> bool:
    """Returns whether the position specified is the upper left corner of a
    square consisting entirely of points of trees."""
    positions = {
        pos,
        pos.step(Direction.E, size),
        pos.step(Direction.S, size),
        pos.step(Direction.SE, size),
    }
    return all(p in data_grid and data_grid[p] == TREE for p in positions)


# ==============================================================================
# PART 2 - also include rotated squares.
# ==============================================================================
def is_rotated_square(pos: Position, data_grid: Grid) -> bool:
    """Returns whether the position specified is the highest point of a rotated
    square at any angle."""
    _ = pos
    _ = data_grid
    return False


# ==============================================================================
# SCRIPT EXECUTION
# ==============================================================================
PROBLEM_PART = 1

# Puzzle constants
TREE = "#"


def main() -> int | str | None:
    """Run the code to find the solution."""
    test_problem_samples()
    return solve(PROBLEM_PART, *get_data())


def test_problem_samples():
    """Verify the given problem examples."""
    part1_cases = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 2, 9: 5, 10: 30}
    # part2_cases = {1: 1, 11: 1, 12: 1, 13: 1, 14: 6, 15: 6, 4: 5, 16: 196}
    part2_cases = {}
    solve_samples(solve, part1_cases, part2_cases)


if __name__ == "__main__":
    print(main())
