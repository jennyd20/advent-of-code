#!/usr/bin/env python3
"""Two-dimensional data helper classes.

Grid, position, direction, trajectory, and cursor.
"""

from __future__ import annotations

import dataclasses
import enum
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import replace
from typing import overload


@dataclasses.dataclass
class Grid[T]:
    """Grid class.

    This class keeps a list of list of objects representing values in rows and
    columns.
    """

    items: list[list[T]]
    max_rows: int
    max_cols: int

    @classmethod
    def create_from_input(
        cls, data: str | list[str], convert_type: Callable[[str], T] = str
    ) -> Grid[T]:
        """Create a grid.

        Generate a grid from either a newline-delimited string or a list of strings.
        """
        rows = data.splitlines() if isinstance(data, str) else data
        items = [[convert_type(x) for x in r] for r in rows]
        return cls(items, len(rows), len(rows[0]) if rows else 0)

    def __repr__(self) -> str:
        """Return the string representation of a grid.

        This is a summary string. Use `.print()` for a full visual
        representation.
        """
        return f"Grid of size {self.max_rows}, {self.max_cols}"

    def __contains__(self, key: Position | tuple[int, int]) -> bool:
        """Return whether the given position is in bounds."""
        pos = self._to_pos(key)
        return 0 <= pos.row < self.max_rows and 0 <= pos.col < self.max_cols

    def __getitem__(self, key: Position | tuple[int, int]) -> T:
        """Enable `grid[pos]` value lookup."""
        # TODO(@J): implement slicing, so grid[0:3, 0:3] returns a subgrid, grid[2, :]
        # returns a row, or grid[:, 0] returns a column.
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

    def has_value(self, pos: Position, val: T) -> bool:
        """Return if the grid has the given value at the specified position."""
        return pos in self and self[pos] == val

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
        """Map each grid value to the set of all positions containing it."""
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
        """Convert tuple to position.

        Ensure that a position represented as a tuple is automatically converted to a
        Position object.
        """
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

    # Initialize with individual row, col ints
    @overload
    def __init__(self, row: int, col: int, /) -> None: ...

    # Initialize with a (row, col) tuple
    @overload
    def __init__(self, coords: tuple[int, int], /) -> None: ...

    def __init__(
        self, row_or_coords: int | tuple[int, int], col: int | None = None
    ) -> None:
        """Initialize Position.

        Initialize with either row, col arguments or a (row, col) tuple.
        """
        if isinstance(row_or_coords, tuple):
            row_val, col_val = row_or_coords
        elif col is not None:
            row_val = row_or_coords
            col_val = col
        else:
            raise TypeError("Expected (row, col) or a 2-tuple of ints")
        object.__setattr__(self, "row", row_val)
        object.__setattr__(self, "col", col_val)

    def __repr__(self) -> str:
        """Return the string representation of a position."""
        return f"({self.row}, {self.col})"

    def __eq__(self, pos: object) -> bool:
        """Compare position against another position object or a (row, col) tuple."""
        if isinstance(pos, tuple):
            return self.row == pos[0] and self.col == pos[1]
        if isinstance(pos, Position):
            return self.row == pos.row and self.col == pos.col
        return NotImplemented

    def step(self, direction: Direction, distance: int = 1) -> Position:
        """Move in the given direction by the specified number of spaces."""
        row_delta, col_delta = direction.value
        return Position(
            self.row + (row_delta * distance), self.col + (col_delta * distance)
        )

    def follow(self, trajectory: Trajectory) -> Position:
        """Move one step along the given trajectory."""
        return Position(
            self.row + trajectory.row_delta, self.col + trajectory.col_delta
        )

    def cardinal_neighbors(self, grid: Grid) -> set[Position]:
        """Return a set of all in-bounds cardinal neighbors in the grid."""
        neighbors = set()
        for d in CARDINAL_DIRECTIONS:
            new_pos = self.step(d)
            if new_pos in grid:
                neighbors.add(new_pos)
        return neighbors

    def get_trajectory(self, target: Position | tuple[int, int]) -> Trajectory:
        """Return the trajectory to the target position."""
        # Support a tuple as an input rather than a Position object
        if isinstance(target, tuple):
            target_row, target_col = target
        else:
            target_row, target_col = target.row, target.col
        return Trajectory(target_row - self.row, target_col - self.col)


class Direction(enum.Enum):
    """Direction class.

    Represents an 8-way compass direction as (row, col) deltas.
    """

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
        """Return a new rotated direction.

        Return the direction after a 90-degree (orthogonal) or 45-degree turn.
        """
        steps = 2 if orthogonal else 1
        if not clockwise:
            steps = -steps
        next_idx = (DIRECTIONS.index(self) + steps) % len(DIRECTIONS)
        return DIRECTIONS[next_idx]


@dataclasses.dataclass(frozen=True, slots=True)
class Trajectory:
    """Trajectory class.

    Represents a movement offset in rows and columns.
    """

    row_delta: int
    col_delta: int

    def __repr__(self) -> str:
        """Return the string representation of a trajectory."""
        return f"(Δ{self.row_delta}, Δ{self.col_delta})"

    def get_trajectory(self) -> tuple[int, int]:
        """Return the trajectory as a row_delta, col_delta tuple."""
        return self.row_delta, self.col_delta

    def rotate(self, clockwise: bool = True, orthogonal: bool = True) -> Trajectory:
        """Return a new rotated trajectory."""
        if orthogonal:
            if clockwise:
                return Trajectory(self.col_delta, -self.row_delta)
            return Trajectory(-self.col_delta, self.row_delta)

        # TODO(@J): In the non-orthogonal case, update row/col by one tick instead of 90
        # degrees
        raise NotImplementedError("Non-orthogonal trajectory rotation")


@dataclasses.dataclass(frozen=True, slots=True)
class Cursor:
    """Cursor class.

    This class represents a position on the grid with at least one of either a direction
    or a trajectory.
    """

    position: Position
    direction: Direction | None = None
    trajectory: Trajectory | None = None

    def __post_init__(self) -> None:
        """Ensure that either a directory or trajectory exists."""
        if self.direction is None and self.trajectory is None:
            raise ValueError(
                "Cursor requires at least one of 'direction' or 'trajectory'"
            )

    def __repr__(self) -> str:
        """Return the string representation of a cursor."""
        parts = [repr(self.position)]
        if self.direction is not None:
            parts.append(self.direction.name)
        if self.trajectory is not None:
            parts.append(repr(self.trajectory))
        return f"Cursor({', '.join(parts)})"

    def step(self, distance: int = 1) -> Cursor:
        """Return a new cursor moved the given distance in its current direction."""
        return replace(
            self,
            position=self.position.step(self._require_direction(), distance),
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
            self,
            direction=self._require_direction().rotate(clockwise, orthogonal),
        )

    def set_direction(self, direction: Direction):
        """Set the direction of the cursor."""
        return replace(self, direction=direction)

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
DIAGONAL_DIRECTION_PAIRS = [
    (Direction.NW, Direction.SE),
    (Direction.NE, Direction.SW),
]
