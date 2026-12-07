from __future__ import annotations
from collections.abc import Callable
import enum
import dataclasses


@dataclasses.dataclass
class Grid[T]:
    """Grid class."""

    input: str | list[str]
    items: list[list[T]]
    max_rows: int
    max_cols: int

    @classmethod
    def create_from_input(
        cls, data: str | list[str], new_type: Callable[[str], T] = str
    ) -> Grid[T]:
        """Generate a grid object based on either 1) an input string with
        newlines delineating rows, or 2) a list of strings."""
        rows = data.splitlines() if isinstance(data, str) else data
        items = []
        for r in rows:
            row_to_list = [new_type(x) for x in r]
            items.append(row_to_list)
        return cls(data, items, len(rows), len(rows[0]))

    def __repr__(self):
        return f"Grid of size {self.max_rows}, {self.max_cols}"

    def get_value(self, pos: Position) -> T:
        """Get the value at a particular position."""
        if not self.in_bounds(pos):
            raise ValueError(f"Position {pos} out of bounds")
        return self.items[pos.row][pos.col]

    def set_value(self, pos: Position, val) -> None:
        """Set the value at a particular position."""
        if not self.in_bounds(pos):
            raise ValueError(f"Position {pos} out of bounds")
        new_row = self.items[pos.row]
        new_row = new_row[: pos.col] + [val] + new_row[pos.col + 1 :]
        self.items[pos.row] = new_row

    def get_positions(self, val: T) -> set[Position]:
        """Get all grid positions that match a value."""
        pos = set()
        for p in self.iter_positions():
            if val == self.get_value(p):
                pos.add(p)
        return pos

    def set_positions(self, val, pos: set[Position]):
        """Set the same value at all given positions."""
        for p in pos:
            self.set_value(p, val)

    def in_bounds(self, pos: Position):
        """Return whether the point is in bounds of the grid."""
        return 0 <= pos.row < self.max_rows and 0 <= pos.col < self.max_cols

    def get_first_value(self, val) -> Position:
        """Iterate through the grid and return the first position that matches
        the value."""
        for p in self.iter_positions():
            if val == self.get_value(p):
                return p
        raise ValueError(f"Value {val} not found in the grid")

    def get_unique_values(self) -> set[T]:
        """Return a set of all unique values in the grid."""
        return set(self.get_value(p) for p in self.iter_positions())

    def to_value_map(self) -> dict[T, set[Position]]:
        """Convert the grid to a dictionary mapping values to all positions of
        that value."""
        all_vals = {}
        for p in self.iter_positions():
            v = self.get_value(p)
            val_pos = all_vals.get(v, set())
            val_pos.add(p)
            all_vals[v] = val_pos
        return all_vals

    def iter_positions(self):
        """Iterate over the grid by row by row."""
        for row in range(self.max_rows):
            for col in range(self.max_cols):
                yield Position(row, col)

    def print(self):
        """Print a visual representation of the grid."""
        print()
        for row in self.items:
            print("".join(str(x) for x in row))
        print()


@dataclasses.dataclass(frozen=True)
class Position:
    """Position class."""

    row: int
    col: int

    def __repr__(self):
        return f"({self.row}, {self.col})"

    def move(self, direction: Direction, distance: int = 1) -> Position:
        """Move in the specified direction."""
        dr, dc = direction.value
        return Position(self.row + (dr * distance), self.col + (dc * distance))

    def orthogonal_neighbors(self, grid: Grid) -> set:
        """Return a set of all valid orthogonal neighbors."""
        orthog_pos = set()
        for d in ORTHOGONAL_DIRECTIONS:
            new_pos = self.move(d)
            if grid.in_bounds(self):
                orthog_pos.add(new_pos)
        return orthog_pos


class Direction(enum.Enum):
    """Direction class."""

    N = (-1, 0)
    NE = (-1, 1)
    E = (0, 1)
    SE = (1, 1)
    S = (1, 0)
    SW = (1, -1)
    W = (0, -1)
    NW = (-1, -1)

    def is_axial(self):
        """Return if the direction is north/south or east/west."""
        row, col = self.value
        return row == 0 or col == 0

    # TODO(@J): implement counterclickwise and orthogonal vs all directions
    def clockwise(self):
        """Return the direction that's clockwise from this one."""
        row, col = self.value
        new_col = -row
        new_row = col
        return Direction((new_row, new_col))


DIRECTIONS = set(Direction)
ORTHOGONAL_DIRECTIONS = {d for d in Direction if d.is_axial()}
DIAGONAL_DIRECTIONS = {d for d in Direction if not d.is_axial()}
DIAGONAL_DIRECTION_PAIRS = [(Direction.NW, Direction.SE), (Direction.NE, Direction.SW)]


@dataclasses.dataclass(frozen=True)
class PositionAndDirection:
    """Position and Direction class."""

    pos: Position
    dir: Direction

    def forward(self) -> PositionAndDirection:
        """Move forward one space in the current direction."""
        return PositionAndDirection(self.pos.move(self.dir), self.dir)

    def rotate(self, clockwise=True) -> PositionAndDirection:
        """Turn to face a new direction"""
        assert self.dir
        _ = clockwise
        # TODO(@J): implement counterclockwise
        new_dir = self.dir.clockwise()  # if clockwise else self.dir.counterclockwise()
        # TODO(@J): implement non-orthogonal case
        return PositionAndDirection(self.pos, new_dir)


Gr = Grid
Po = Position
Di = Direction
PoDi = PositionAndDirection
