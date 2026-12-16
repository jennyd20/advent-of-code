#!/usr/bin/env python3
"""Two-dimensional data helper classes.

Grid, Position, Direction, Trajectory, and Cursor.
"""

from __future__ import annotations

import copy
import dataclasses
import enum
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator
from dataclasses import replace
from typing import Any, NamedTuple, Never

type Coord = Position | tuple[int, int]
_COORDINATE_TUPLE_LENGTH = 2


@dataclasses.dataclass
class Grid[T]:
    """Represent objects in rows and columns."""

    items: list[list[T]]

    def __post_init__(self) -> None:
        """Verify non-empty rectangular dimensions after grid initialization."""
        if self.items and (
            self.max_cols == 0 or any(len(row) != self.max_cols for row in self.items)
        ):
            raise ValueError("Grid rows must be non-empty and of equal length")

    @property
    def max_rows(self) -> int:
        """Return the number of rows in the grid."""
        return len(self.items)

    @property
    def max_cols(self) -> int:
        """Return the number of columns in the grid."""
        return len(self.items[0]) if self.items else 0

    @classmethod
    def create_from_input(
        cls, data: str | list[str], convert_type: Callable[[str], T] = str
    ) -> Grid[T]:
        """Create a grid.

        Generate a grid from either a newline-delimited string or a list of strings.
        """
        rows = data.splitlines() if isinstance(data, str) else data
        if not rows or rows == [""]:
            return cls([])
        items = [[convert_type(x) for x in r] for r in rows]
        return cls(items)

    def __repr__(self) -> str:
        """Return a summary string representation of the grid."""
        return f"Grid of size {self.max_rows}, {self.max_cols}"

    def __str__(self) -> str:
        """Return a full visual string representation of the grid."""
        return "\n".join("".join(str(x) for x in row) for row in self.items)

    def __len__(self) -> int:
        """Return the total number of cells in the grid."""
        return self.max_rows * self.max_cols

    def __contains__(self, key: object) -> bool:
        """Return whether the given position is in bounds."""
        try:
            pos = self._to_pos(key)
        except TypeError:
            return False
        return 0 <= pos.row < self.max_rows and 0 <= pos.col < self.max_cols

    def __getitem__(self, key: Coord) -> T:
        """Enable `grid[pos]` value lookup."""
        # TODO(@J): implement slicing, so grid[0:3, 0:3] returns a subgrid, grid[2, :]
        # returns a row, or grid[:, 0] returns a column.
        pos = self._require_in_bounds_pos(key)
        return self.items[pos.row][pos.col]

    def __setitem__(self, key: Coord, val: T) -> None:
        """Enable `grid[pos] = val` mutation."""
        pos = self._require_in_bounds_pos(key)
        self.items[pos.row][pos.col] = val

    def __iter__(self) -> Iterator[Position]:
        """Iterate over all grid positions row by row."""
        for row in range(self.max_rows):
            for col in range(self.max_cols):
                yield Position(row, col)

    def has_value(self, key: Coord, val: T) -> bool:
        """Return if the grid has the given value at the specified position."""
        return key in self and self[key] == val

    def get_positions(self, val: T) -> set[Position]:
        """Get all grid positions that match a value."""
        return {
            Position(r, c)
            for r, row in enumerate(self.items)
            for c, cell in enumerate(row)
            if cell == val
        }

    def set_positions(self, val: T, positions: Iterable[Coord]) -> None:
        """Set the same value at all given positions."""
        for pos in positions:
            self[pos] = val

    def find_first(self, val: T) -> Position:
        """Return the first grid position that matches the given value."""
        for r, row in enumerate(self.items):
            for c, cell in enumerate(row):
                if cell == val:
                    return Position(r, c)
        raise ValueError(f"Value {val} not found in the grid")

    def get_unique_values(self) -> set[T]:
        """Return a set of all unique values in the grid."""
        return {item for row in self.items for item in row}

    def value_map(self) -> dict[T, set[Position]]:
        """Map each grid value to the set of all positions containing it."""
        all_vals: dict[T, set[Position]] = defaultdict(set)
        for r, row in enumerate(self.items):
            for c, cell in enumerate(row):
                all_vals[cell].add(Position(r, c))
        return dict(all_vals)

    def copy(self, deep: bool = False) -> Grid[T]:
        """Return a copy of the grid (deep copy if `deep=True`)."""
        items = (
            copy.deepcopy(self.items) if deep else [row.copy() for row in self.items]
        )
        return Grid(items)

    def rows(self) -> Iterator[list[T]]:
        """Yield each row of the grid from top to bottom."""
        yield from self.items

    def cols(self) -> Iterator[list[T]]:
        """Yield each column of the grid from left to right."""
        for c in range(self.max_cols):
            yield [self.items[r][c] for r in range(self.max_rows)]

    def _to_pos(self, key: object) -> Position:
        """Validate and convert a coordinate to a Position object."""
        if isinstance(key, Position):
            return key
        if (
            isinstance(key, tuple)
            and len(key) == _COORDINATE_TUPLE_LENGTH
            and all(type(x) is int for x in key)
        ):
            return Position(*key)
        raise TypeError(f"Expected Position or 2-tuple of ints, got {key!r}")

    def _require_in_bounds_pos(self, key: Coord) -> Position:
        """Validate that the coordinate is in bounds and return it as a Position."""
        pos = self._to_pos(key)
        if pos not in self:
            raise IndexError(f"Position {pos} out of bounds")
        return pos


class Position(NamedTuple):
    """Represent a row and column coordinate."""

    row: int
    col: int

    def __repr__(self) -> str:
        """Return the string representation of a position."""
        return f"({self.row}, {self.col})"

    def __add__(self, tj: Trajectory) -> Position:  # type: ignore[override]
        """Offset position by a trajectory."""
        if not isinstance(tj, Trajectory):
            return NotImplemented
        return Position(self.row + tj.row_delta, self.col + tj.col_delta)

    def __radd__(self, tj: Trajectory) -> Position:
        """Support `trajectory + position` addition."""
        return self + tj

    def __mul__(self, other: Never) -> Never:  # type: ignore[override]
        """Disallow tuple repetition on Position."""
        raise TypeError("Position does not support multiplication")

    def __rmul__(self, other: Never) -> Never:  # type: ignore[override]
        """Disallow tuple repetition on Position."""
        raise TypeError("Position does not support multiplication")

    def __sub__(self, target: Coord) -> Trajectory:
        """Return the trajectory from `target` to this position."""
        if isinstance(target, Position):
            target_row, target_col = target
        elif (
            isinstance(target, tuple)
            and len(target) == _COORDINATE_TUPLE_LENGTH
            and all(type(x) is int for x in target)
        ):
            target_row, target_col = target
        else:
            return NotImplemented
        return Trajectory(self.row - target_row, self.col - target_col)

    def step(self, direction: Direction, steps: int = 1) -> Position:
        """Move in the given direction by the specified number of steps."""
        row_delta, col_delta = direction.value
        return Position(self.row + (row_delta * steps), self.col + (col_delta * steps))

    def follow(self, trajectory: Trajectory, steps: int = 1) -> Position:
        """Move along the given trajectory by the specified number of steps.

        Can also use addition and a multiplier, for example: `pos + (trajectory * 3)`.
        """
        return Position(
            self.row + (trajectory.row_delta * steps),
            self.col + (trajectory.col_delta * steps),
        )

    def neighbors(
        self, grid: Grid[Any], include_diagonals: bool = False
    ) -> set[Position]:
        """Return a set of all in-bounds neighbors in the grid."""
        dirs = DIRECTIONS if include_diagonals else CARDINAL_DIRECTIONS
        return {pos for d in dirs if (pos := self.step(d)) in grid}

    def get_trajectory_to(self, target: Coord) -> Trajectory:
        """Return the trajectory to the target position.

        Can also use subtraction: `target_pos - current_pos`.
        """
        target_row, target_col = target
        return Trajectory(target_row - self.row, target_col - self.col)


class Direction(enum.Enum):
    """Represent an 8-way compass direction as (row, col) deltas."""

    # Keep these in clockwise order.
    N = (-1, 0)
    NE = (-1, 1)
    E = (0, 1)
    SE = (1, 1)
    S = (1, 0)
    SW = (1, -1)
    W = (0, -1)
    NW = (-1, -1)

    @property
    def trajectory(self) -> Trajectory:
        """Return this direction as a 1-step Trajectory."""
        return Trajectory(*self.value)

    def is_cardinal(self) -> bool:
        """Return whether the direction is north, south, east, or west."""
        row, col = self.value
        return row == 0 or col == 0

    def rotate(self, clockwise: bool = True, orthogonal: bool = True) -> Direction:
        """Return a rotated direction.

        Return the direction after a 90-degree (orthogonal) or 45-degree turn.
        """
        steps = 2 if orthogonal else 1
        if not clockwise:
            steps = -steps
        next_idx = (DIRECTIONS.index(self) + steps) % len(DIRECTIONS)
        return DIRECTIONS[next_idx]


# Direction constants
DIRECTIONS = tuple(Direction)
CARDINAL_DIRECTIONS = tuple(d for d in Direction if d.is_cardinal())
DIAGONAL_DIRECTIONS = tuple(d for d in Direction if not d.is_cardinal())
DIAGONAL_DIRECTION_PAIRS = (
    (Direction.NW, Direction.SE),
    (Direction.NE, Direction.SW),
)


@dataclasses.dataclass(frozen=True, slots=True)
class Trajectory:
    """Represent a movement offset in rows and columns."""

    row_delta: int
    col_delta: int

    def __repr__(self) -> str:
        """Return the string representation of a trajectory."""
        return f"Δ({self.row_delta}, {self.col_delta})"

    def __neg__(self) -> Trajectory:
        """Return the negative trajectory."""
        return Trajectory(-self.row_delta, -self.col_delta)

    def __add__(self, added_tj: Trajectory) -> Trajectory:
        """Return the sum of two trajectories."""
        if not isinstance(added_tj, Trajectory):
            return NotImplemented
        return Trajectory(
            self.row_delta + added_tj.row_delta, self.col_delta + added_tj.col_delta
        )

    def __sub__(self, subtracted_tj: Trajectory) -> Trajectory:
        """Return the difference of two trajectories."""
        if not isinstance(subtracted_tj, Trajectory):
            return NotImplemented
        return Trajectory(
            self.row_delta - subtracted_tj.row_delta,
            self.col_delta - subtracted_tj.col_delta,
        )

    def __mul__(self, scale: int) -> Trajectory:
        """Return the trajectory scaled by the given factor."""
        if type(scale) is not int:
            return NotImplemented
        return Trajectory(self.row_delta * scale, self.col_delta * scale)

    def __rmul__(self, scale: int) -> Trajectory:
        """Support `scale * trajectory` scaling."""
        if type(scale) is not int:
            return NotImplemented
        return self * scale

    def __iter__(self) -> Iterator[int]:
        """Return the trajectory as an iterable of row_delta, col_delta."""
        yield self.row_delta
        yield self.col_delta

    def rotate(self, clockwise: bool = True, orthogonal: bool = True) -> Trajectory:
        """Return a rotated trajectory."""
        if orthogonal:
            if clockwise:
                return Trajectory(self.col_delta, -self.row_delta)
            return Trajectory(-self.col_delta, self.row_delta)

        # TODO(@J): In the non-orthogonal case, update row/col by one tick instead of 90
        # degrees
        raise NotImplementedError("Non-orthogonal trajectory rotation")


@dataclasses.dataclass(frozen=True, slots=True)
class Cursor:
    """Represent a position on the grid with a direction and/or trajectory."""

    position: Position
    direction: Direction | None = None
    trajectory: Trajectory | None = None

    def __post_init__(self) -> None:
        """Default direction to North if neither direction nor trajectory is given."""
        if self.direction is None and self.trajectory is None:
            object.__setattr__(self, "direction", Direction.N)

    def __repr__(self) -> str:
        """Return the string representation of a cursor."""
        parts = [repr(self.position)]
        if self.direction is not None:
            parts.append(self.direction.name)
        if self.trajectory is not None:
            parts.append(repr(self.trajectory))
        return f"Cursor({', '.join(parts)})"

    def step(self, steps: int = 1) -> Cursor:
        """Return a cursor moved the given number of steps in its current direction."""
        return replace(
            self,
            position=self.position.step(
                self._require(self.direction, "direction"), steps
            ),
        )

    def follow(self, trajectory: Trajectory | None = None, steps: int = 1) -> Cursor:
        """Return a cursor moved along its stored or provided trajectory."""
        active_trajectory = (
            trajectory
            if trajectory is not None
            else self._require(self.trajectory, "trajectory")
        )
        return replace(self, position=self.position.follow(active_trajectory, steps))

    def rotate(self, clockwise: bool = True, orthogonal: bool = True) -> Cursor:
        """Return a cursor turned to face a new direction."""
        return replace(
            self,
            direction=self._require(self.direction, "direction").rotate(
                clockwise, orthogonal
            ),
        )

    def set_direction(self, direction: Direction | None) -> Cursor:
        """Return a cursor with the given direction."""
        return replace(self, direction=direction)

    def set_trajectory(self, trajectory: Trajectory | None) -> Cursor:
        """Return a cursor with the given trajectory."""
        return replace(self, trajectory=trajectory)

    @staticmethod
    def _require[U](val: U | None, name: str) -> U:
        """Return the value if not None, otherwise raise ValueError."""
        if val is None:
            raise ValueError(f"Cursor must have a {name} for this operation")
        return val
