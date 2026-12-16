#!/usr/bin/env python3
"""Advent of Code 2026 - Day 3.

https://adventofcode.com/2026/day/3
"""

from utils.aoc_helpers import get_data, solve_samples
from utils.grid import Grid, Position


# ======================================================================================
# MAIN SOLVER
# ======================================================================================
def solve(part: int, data: list[str], data_label: str | None = None) -> int:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {part} ({data_label})...")

    data_grid = Grid.create_from_input(data)

    total_squares = 0
    for i in data_grid:
        total_squares += count_valid_squares(i, data_grid, part)
    return total_squares


def count_valid_squares(pos: Position, data_grid: Grid, part: int) -> int:
    """Count squares that meet the Tree corner requirements.

    Count the number of squares (of any size) starting with this position as
    the top-left corner, where each square's corner is a tree.
    """
    total_squares = 0
    if data_grid.has_value(pos, TREE):
        # Since this corner is a tree, for all other trees in range (the range depends
        # on the part), see if you can make a square by rotating the trajectory from the
        # 1st to 2nd tree.

        row_range = 1 if part == 1 else min(data_grid.max_rows, data_grid.max_cols)
        max_row = pos.row + row_range
        for r in range(pos.row, max_row):
            max_col = min(data_grid.max_rows, data_grid.max_cols)
            for c in range(pos.col + 1, max_col):
                # Check if these two points make a valid square
                if is_valid_square(pos, Position(r, c), data_grid):
                    total_squares += 1
    return total_squares


def is_valid_square(corner1: Position, corner2: Position, data_grid: Grid) -> bool:
    """Return whether a valid square can be made from the given corners.

    A square is valid if there are trees at all four corners. Given a starting
    position and the position of a 2nd tree, verify if the 3rd and 4th points
    made from the rotated trajectory between them are also trees. Using a
    trajectory accounts for both orthogonal and rotated squares.
    """
    # Not valid if the corner is matching on itself or the corner isn't a tree.
    if corner1 == corner2 or not data_grid.has_value(corner2, TREE):
        return False

    # Calculate the trajectory and apply it to each point to get the next corner, then
    # verify that corner is a tree.
    tj = corner1.get_trajectory_to(corner2)

    corner = corner2
    # Already checked two corners, so only need to check two more.
    for _ in range(2):
        tj = tj.rotate()
        corner = corner.follow(tj)
        if not data_grid.has_value(corner, TREE):
            return False
    return True


# ======================================================================================
# SCRIPT EXECUTION
# ======================================================================================
PART = 2

# Puzzle constants
TREE = "#"


def main() -> int | None:
    """Run the code to find the solution."""
    test_problem_samples()
    return solve(PART, *get_data())


def test_problem_samples():
    """Verify the given problem examples."""
    part_1_cases = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 2, 9: 5, 10: 30}
    part_2_cases = {1: 1, 11: 1, 12: 1, 13: 1, 14: 6, 15: 6, 4: 5, 16: 196}
    solve_samples(solve, part_1_cases, part_2_cases)


if __name__ == "__main__":
    print(main())
