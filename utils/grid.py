#!/usr/bin/env python3
"""Two-dimensional data helper classes - grid, position, direction, trajectory,
and cursor."""

from __future__ import annotations

import enum
import dataclasses
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import replace


@dataclasses.dataclass
class Grid[T]:
    """Grid class - keeps a list of list of objects representing values in rows
    and columns."""

    input: str | list[str] | None
    items: list[list[T]]
    max_rows: int
    max_cols: int

    @classmethod
    def create_from_input(
        cls, data: str | list[str], convert_type: Callable[[str], T] = str
    ) -> Grid[T]:
        """Generate a grid from either a newline-delimited string or a list of
        strings."""
        rows = data.splitlines() if isinstance(data, str) else data
        items = [[convert_type(x) for x in r] for r in rows]
        return cls(data, items, len(rows), len(rows[0]) if rows else 0)

    def __repr__(self) -> str:
        return f"Grid of size {self.max_rows}, {self.max_cols}"

    def __contains__(self, key: Position | tuple[int, int]) -> bool:
        """Return whether the given position or coordinate tuple is in bounds."""
        pos = self._to_pos(key)
        return 0 <= pos.row < self.max_rows and 0 <= pos.col < self.max_cols

    def __getitem__(self, key: Position | tuple[int, int]) -> T:
        """Enable `grid[pos]` value lookup."""
        # TODO(@J): implement slicing, so grid[0:3, 0:3] returns a subgrid,
        # grid[2, :] returns a row, or grid[:, 0] returns a column.
        pos = self._require_in_bounds(self._to_pos(key))
        return self.items[pos.row][pos.col]

    def __setitem__(self, key: Position | tuple[int, int], val: T) -> None:
        """Enable `grid[pos] = val` mutation."""
        pos = self._require_in_bounds(self._to_pos(key))
        self.items[pos.row][pos.col] = val

    def __iter__(self) -> Iterator[Position]:
        """Iterate over all grid positions row by row."""
        for row in range(self.max_rows):
            for col in range(self.max_cols):
                yield Position(row, col)

    def get_value(self, pos: Position) -> T:
        """Get the value at a particular position."""
        return self[pos]

    def set_value(self, pos: Position, val: T) -> None:
        """Set the value at a particular position."""
        self[pos] = val

    def get_positions(self, val: T) -> set[Position]:
        """Get all grid positions that match a value."""
        return {
            Position(r, c)
            for r, row in enumerate(self.items)
            for c, item in enumerate(row)
            if item == val
        }

    def set_positions(self, val: T, positions: set[Position]) -> None:
        """Set the same value at all given positions."""
        for pos in positions:
            self[pos] = val

    def find_first(self, val: T) -> Position:
        """Return the first grid position that matches the given value."""
        for p in self:
            if self[p] == val:
                return p
        raise ValueError(f"Value {val} not found in the grid")

    def get_unique_values(self) -> set[T]:
        """Return a set of all unique values in the grid."""
        return {item for row in self.items for item in row}

    def value_map(self) -> dict[T, set[Position]]:
        """Map each unique grid value to the set of all positions containing it."""
        all_vals: dict[T, set[Position]] = defaultdict(set)
        for r, row in enumerate(self.items):
            for c, item in enumerate(row):
                all_vals[item].add(Position(r, c))
        return dict(all_vals)

    def print(self) -> None:
        """Print a visual representation of the grid."""
        print()
        for row in self.items:
            print("".join(str(x) for x in row))
        print()

    def _to_pos(self, key: Position | tuple[int, int]) -> Position:
        """Ensure that a position represented as a tuple is automatically
        converted to a Position object."""
        return key if isinstance(key, Position) else Position(*key)

    def _require_in_bounds(self, pos: Position) -> Position:
        """Validate that the position is in bounds and return it."""
        if pos not in self:
            raise IndexError(f"Position {pos} out of bounds")
        return pos


@dataclasses.dataclass(frozen=True, slots=True)
class Position:
    """Position class - represents a row and column coordinate."""

    row: int
    col: int

    def __repr__(self) -> str:
        return f"({self.row}, {self.col})"

    def step(self, direction: Direction, distance: int = 1) -> Position:
        """Move in the given direction by the specified number of spaces."""
        row_delta, col_delta = direction.value
        return Position(
            self.row + (row_delta * distance), self.col + (col_delta * distance)
        )

    def follow(self, trajectory: Trajectory) -> Position:
        """Move one step along the given trajectory."""
        return replace(
            self,
            row=self.row + trajectory.row_delta,
            col=self.col + trajectory.col_delta,
        )

    def cardinal_neighbors(self, grid: Grid) -> set[Position]:
        """Return a set of all in-bounds cardinal neighbors in the grid."""
        neighbors = set()
        for d in CARDINAL_DIRECTIONS:
            new_pos = self.step(d)
            if new_pos in grid:
                neighbors.add(new_pos)
        return neighbors


class Direction(enum.Enum):
    """Direction class - represents an 8-way compass direction as (row, col)
    deltas."""

    # Keep these in clockwise order.
    N = (-1, 0)
    NE = (-1, 1)
    E = (0, 1)
    SE = (1, 1)
    S = (1, 0)
    SW = (1, -1)
    W = (0, -1)
    NW = (-1, -1)

    def is_cardinal(self) -> bool:
        """Return whether the direction is north, south, east, or west."""
        row, col = self.value
        return row == 0 or col == 0

    def rotate(self, clockwise: bool = True, orthogonal: bool = True) -> Direction:
        """Return the direction after a 90-degree (orthogonal) or 45-degree
        turn."""
        steps = 2 if orthogonal else 1
        if not clockwise:
            steps = -steps
        next_idx = (DIRECTIONS.index(self) + steps) % len(DIRECTIONS)
        return DIRECTIONS[next_idx]


@dataclasses.dataclass(frozen=True, slots=True)
class Trajectory:
    """Trajectory class - represents a movement offset in rows and columns."""

    row_delta: int
    col_delta: int

    def __repr__(self) -> str:
        return f"Δ({self.row_delta}, {self.col_delta})"


@dataclasses.dataclass(frozen=True, slots=True)
class Cursor:
    """Cursor class - represents a point with at least one of either a direction
    or a trajectory."""

    position: Position
    direction: Direction | None = None
    trajectory: Trajectory | None = None

    def __post_init__(self) -> None:
        if self.direction is None and self.trajectory is None:
            raise ValueError(
                "Cursor requires at least one of 'direction' or 'trajectory'"
            )

    def __repr__(self) -> str:
        parts = [repr(self.position)]
        if self.direction is not None:
            parts.append(self.direction.name)
        if self.trajectory is not None:
            parts.append(repr(self.trajectory))
        return f"Cursor({', '.join(parts)})"

    def step(self, distance: int = 1) -> Cursor:
        """Return a new cursor moved the given distance in its current
        direction."""
        return replace(
            self, position=self.position.step(self._require_direction(), distance)
        )

    def follow(self) -> Cursor:
        """Return a new cursor moved one step along its trajectory."""
        return replace(
            self,
            position=self.position.follow(self._require_trajectory()),
        )

    def rotate(self, clockwise: bool = True, orthogonal: bool = True) -> Cursor:
        """Return a new cursor turned to face a new direction."""
        return replace(
            self, direction=self._require_direction().rotate(clockwise, orthogonal)
        )

    def _require_direction(self) -> Direction:
        """Raise a ValueError if the cursor has no direction."""
        if self.direction is None:
            raise ValueError("Cursor must have a direction for this operation")
        return self.direction

    def _require_trajectory(self) -> Trajectory:
        """Raise a ValueError if the cursor has no trajectory."""
        if self.trajectory is None:
            raise ValueError("Cursor must have a trajectory for this operation")
        return self.trajectory


# Constants
DIRECTIONS = tuple(Direction)
CARDINAL_DIRECTIONS = {d for d in Direction if d.is_cardinal()}
DIAGONAL_DIRECTIONS = {d for d in Direction if not d.is_cardinal()}
DIAGONAL_DIRECTION_PAIRS = [(Direction.NW, Direction.SE), (Direction.NE, Direction.SW)]
