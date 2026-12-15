"""Test the utils/grid.py module.

Written primarily by Google Gemini.
"""

import pytest

from utils.grid import (
    CARDINAL_DIRECTIONS,
    DIAGONAL_DIRECTIONS,
    DIRECTIONS,
    Cursor,
    Direction,
    Grid,
    Position,
    Trajectory,
)


# --------------------------------------------------------------------------------------
# Grid Tests
# --------------------------------------------------------------------------------------
def test_grid_creation() -> None:
    """Test grid creation."""
    raw = "123\n456"
    g_str = Grid.create_from_input(raw, convert_type=int)
    g_list = Grid.create_from_input(["123", "456"], convert_type=int)

    assert g_str.max_rows == 2
    assert g_str.max_cols == 3
    assert g_str.items == [[1, 2, 3], [4, 5, 6]]
    assert g_list.items == g_str.items
    assert repr(g_str) == "Grid of size 2, 3"

    g = Grid.create_from_input("")
    assert g.max_rows == 0
    assert g.max_cols == 0
    assert not list(g)


def test_grid_contains_and_bounds() -> None:
    """Test grid contains and bounds."""
    g = Grid.create_from_input(["ab", "cd"])

    assert Position(0, 0) in g
    assert (1, 1) in g
    assert Position(-1, 0) not in g
    assert (0, -1) not in g
    assert Position(2, 0) not in g
    assert (0, 2) not in g


def test_grid_getitem_and_setitem() -> None:
    """Test grid get and set items."""
    g = Grid.create_from_input(["ab", "cd"])

    assert g[Position(0, 1)] == "b"
    assert g[1, 0] == "c"

    g[Position(0, 1)] = "X"
    g[1, 0] = "Y"
    assert g.get_value(Position(0, 1)) == "X"
    assert g.get_value(Position(1, 0)) == "Y"

    with pytest.raises(IndexError):
        _ = g[Position(-1, 0)]

    with pytest.raises(IndexError):
        g[2, 2] = "Z"


def test_grid_iteration_and_queries() -> None:
    """Test grid iteration."""
    g = Grid.create_from_input(["#.#", "..#"])

    assert list(g) == [
        Position(0, 0),
        Position(0, 1),
        Position(0, 2),
        Position(1, 0),
        Position(1, 1),
        Position(1, 2),
    ]
    assert g.get_unique_values() == {"#", "."}
    assert g.find_first(".") == Position(0, 1)
    assert g.get_positions("#") == {
        Position(0, 0),
        Position(0, 2),
        Position(1, 2),
    }
    assert g.value_map() == {
        "#": {Position(0, 0), Position(0, 2), Position(1, 2)},
        ".": {Position(0, 1), Position(1, 0), Position(1, 1)},
    }

    with pytest.raises(ValueError):
        g.find_first("@")


def test_grid_set_positions() -> None:
    g = Grid.create_from_input(["...", "..."])
    targets = {Position(0, 0), Position(1, 2)}
    g.set_positions("O", targets)

    assert g.get_positions("O") == targets


# --------------------------------------------------------------------------------------
# Position Tests
# --------------------------------------------------------------------------------------
def test_position_step_and_follow() -> None:
    pos = Position(2, 3)
    assert repr(pos) == "(2, 3)"
    assert pos.step(Direction.N) == Position(1, 3)
    assert pos.step(Direction.SE, distance=2) == Position(4, 5)
    assert pos.follow(Trajectory(-2, 4)) == Position(0, 7)


def test_position_cardinal_neighbors() -> None:
    g = Grid.create_from_input(["...", "...", "..."])

    corner = Position(0, 0)
    assert corner.cardinal_neighbors(g) == {Position(0, 1), Position(1, 0)}

    center = Position(1, 1)
    assert center.cardinal_neighbors(g) == {
        Position(0, 1),
        Position(1, 2),
        Position(2, 1),
        Position(1, 0),
    }


def test_position_get_trajectory() -> None:
    pos = Position(5, 5)
    assert pos.get_trajectory(Position(0, 0)) == Trajectory(-5, -5)
    assert pos.get_trajectory(Position(10, 9)) == Trajectory(5, 4)
    assert pos.get_trajectory(Position(-2, 6)) == Trajectory(-7, 1)


# --------------------------------------------------------------------------------------
# Direction Tests
# --------------------------------------------------------------------------------------
def test_direction_classification_and_constants() -> None:
    assert len(DIRECTIONS) == 8
    assert CARDINAL_DIRECTIONS == {
        Direction.N,
        Direction.E,
        Direction.S,
        Direction.W,
    }
    assert DIAGONAL_DIRECTIONS == {
        Direction.NE,
        Direction.SE,
        Direction.SW,
        Direction.NW,
    }


def test_direction_rotate_orthogonal_and_eighth() -> None:
    # 90-degree (orthogonal) turns
    assert Direction.N.rotate(clockwise=True, orthogonal=True) == Direction.E
    assert Direction.N.rotate(clockwise=False, orthogonal=True) == Direction.W
    assert Direction.NE.rotate(clockwise=True, orthogonal=True) == Direction.SE

    # 45-degree (eighth) turns
    assert Direction.N.rotate(clockwise=True, orthogonal=False) == Direction.NE
    assert Direction.N.rotate(clockwise=False, orthogonal=False) == Direction.NW
    assert Direction.NW.rotate(clockwise=True, orthogonal=False) == Direction.N


# --------------------------------------------------------------------------------------
# Trajectory & Cursor Tests
# --------------------------------------------------------------------------------------
def test_trajectory_repr() -> None:
    tj = Trajectory(-1, 3)
    assert repr(tj) == "Δ(-1, 3)"


def test_get_trajectory() -> None:
    tj = Trajectory(-4, -6)
    assert tj.get_trajectory() == (-4, -6)


def test_trajectory_rotate_clockwise() -> None:
    tj = Trajectory(2, -1)
    assert (tj := tj.rotate()) == (-1, -2)
    assert (tj := tj.rotate()) == (-2, 1)
    assert (tj := tj.rotate()) == (1, 2)
    assert (tj := tj.rotate()) == (2, -1)


def test_trajectory_rotate_counterclockwise() -> None:
    tj = Trajectory(-3, -4)
    assert (tj := tj.rotate(False)) == (4, -3)
    assert (tj := tj.rotate(False)) == (3, 4)
    assert (tj := tj.rotate(False)) == (-4, 3)
    assert (tj := tj.rotate(False)) == (-3, 4)


def test_cursor_validation_and_repr() -> None:
    pos = Position(1, 2)

    with pytest.raises(ValueError, match="at least one"):
        Cursor(pos)

    c_dir = Cursor(pos, direction=Direction.E)
    c_tj = Cursor(pos, trajectory=Trajectory(2, -1))
    c_both = Cursor(pos, direction=Direction.E, trajectory=Trajectory(2, -1))

    assert repr(c_dir) == "Cursor((1, 2), E)"
    assert repr(c_tj) == "Cursor((1, 2), Δ(2, -1))"
    assert repr(c_both) == "Cursor((1, 2), E, Δ(2, -1))"


def test_cursor_movement_and_immutability() -> None:
    start = Cursor(Position(5, 5), direction=Direction.N, trajectory=Trajectory(1, 2))

    moved = start.step(3)
    assert moved == Cursor(
        Position(2, 5), direction=Direction.N, trajectory=Trajectory(1, 2)
    )
    assert start.position == Position(5, 5)  # Original stays unchanged

    turned = start.rotate(clockwise=False, orthogonal=False)
    assert turned.direction == Direction.NW
    assert start.direction == Direction.N

    followed = start.follow()
    assert followed.position == Position(6, 7)


def test_cursor_missing_optional_attributes_raise() -> None:
    pos = Position(0, 0)
    dir_only = Cursor(pos, direction=Direction.S)
    tj_only = Cursor(pos, trajectory=Trajectory(1, 1))

    with pytest.raises(ValueError, match="trajectory"):
        dir_only.follow()

    with pytest.raises(ValueError, match="direction"):
        tj_only.step()

    with pytest.raises(ValueError, match="direction"):
        tj_only.rotate()
