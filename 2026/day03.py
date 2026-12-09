#!/usr/bin/env python3
"""
Advent of Code 2026 - Day 3
https://adventofcode.com/2026/day/3
"""

from utils.file_io import get_data
from utils.grid import Grid, Position, Direction


# ==============================================================================
# MAIN SOLVER
# ==============================================================================
def solve(
    problem_part: int, data: list[str], data_label: str | None = None
) -> str | int:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {problem_part} ({data_label})...")

    data_grid = Grid.create_from_input(data)
    poi = "#"

    total_squares = 0
    for i in data_grid:
        total_squares += count_valid_squares(i, data_grid, poi, problem_part)
    return total_squares


def count_valid_squares(
    pos: Position, data_grid: Grid, poi: str, problem_part: int
) -> int:
    """Count the number of squares (of any size) consisting of points of
    interest that can be formed with the position as the top left corner."""
    # Find the maximum size of square that can be created from this point before
    # running over the edge of the grid.
    total_squares = 0
    max_col = min(data_grid.max_rows - pos.row, data_grid.max_cols - pos.col)
    total_squares = sum(
        is_orthogonal_square(pos, i, data_grid, poi) for i in range(1, max_col)
    )
    # If in part two, also include rotated squares.
    if problem_part == 2:
        total_squares += sum(
            is_rotated_square(pos, data_grid, poi) for i in range(1, 1)
        )
    return total_squares


# ==============================================================================
# PART 1 - only count orthogonal squares.
# ==============================================================================
def is_orthogonal_square(pos: Position, size: int, data_grid: Grid, poi: str) -> bool:
    """Returns whether the position specified is the upper left corner of a
    square consisting entirely of points of points of interest."""
    positions = {
        pos,
        pos.step(Direction.E, size),
        pos.step(Direction.S, size),
        pos.step(Direction.SE, size),
    }
    return all(p in data_grid and data_grid[p] == poi for p in positions)


# ==============================================================================
# PART 2 - also include rotated squares.
# ==============================================================================
def is_rotated_square(pos: Position, data_grid: Grid, poi: str) -> bool:
    """Returns whether the position specified is the highest point of a rotated
    square at any angle."""
    _ = pos
    _ = data_grid
    _ = poi
    return False


# ==============================================================================
# SCRIPT EXECUTION
# ==============================================================================
PROBLEM_PART = 1


def main(
    problem_part: int = PROBLEM_PART,
) -> str | int | None:
    """Run the code to find the solution."""
    # Check the examples given in the problem set.
    verify_examples()
    return solve(problem_part, *get_data())


def verify_examples():
    """Verify the given problem examples."""
    part1_cases = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 2, 9: 5, 10: 30}
    test_samples(1, part1_cases)

    # part2_cases = {1: 1, 11: 1, 12: 1, 13: 1, 14: 6, 15: 6, 4: 5, 16: 196}

    # test_samples(2, part2_cases)
    # assert solve(2, *get_data(1)) == 1
    # assert solve(2, *get_data(11)) == 1
    # assert solve(2, *get_data(12)) == 1
    # assert solve(2, *get_data(13)) == 1
    # assert solve(2, *get_data(14)) == 6
    # assert solve(2, *get_data(15)) == 6
    # assert solve(2, *get_data(4)) == 5
    # assert solve(2, *get_data(16)) == 196


def test_samples(part_num, test_cases):
    """Compare expected outputs against problem samples."""
    for sample_input, expected in test_cases.items():
        actual = solve(part_num, *get_data(sample_input, use_label=True))
        assert actual == expected, f"Expected {expected}, got {actual}"


if __name__ == "__main__":
    print(main())
