"""Test the utils/grid.py module.

Written primarily by Google AI.
"""

import pytest

from utils.grid import (
    CARDINAL_DIRECTIONS,
    DIAGONAL_DIRECTION_PAIRS,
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
def test_grid_creation_and_validation() -> None:
    """Test grid creation, empty inputs, and rectangular validation."""
    raw = "123\n456"
    g_str = Grid.create_from_input(raw, convert_type=int)
    g_list = Grid.create_from_input(["123", "456"], convert_type=int)

    assert g_str.max_rows == 2
    assert g_str.max_cols == 3
    assert len(g_str) == 6
    assert g_str.items == [[1, 2, 3], [4, 5, 6]]
    assert g_list.items == g_str.items
    assert repr(g_str) == "Grid of size 2, 3"
    assert str(g_str) == "123\n456"

    for empty_input in ("", []):
        g = Grid.create_from_input(empty_input)
        assert g.max_rows == 0
        assert g.max_cols == 0
        assert len(g) == 0
        assert not g
        assert not list(g)

    assert Grid.create_from_input([""]).max_rows == 0

    with pytest.raises(ValueError, match="non-empty and of equal length"):
        Grid([[1, 2], [3]])

    with pytest.raises(ValueError, match="non-empty and of equal length"):
        Grid([[]])


def test_grid_contains_and_bounds() -> None:
    """Test grid contains, bounds, and coordinate type rejection."""
    g = Grid.create_from_input(["ab", "cd"])

    assert Position(0, 0) in g
    assert (1, 1) in g
    assert Position(-1, 0) not in g
    assert (0, -1) not in g
    assert Position(2, 0) not in g
    assert (0, 2) not in g
    assert (1, 2, 3) not in g
    assert "0, 0" not in g
    assert (True, False) not in g


def test_grid_getitem_and_setitem() -> None:
    """Test grid get/set items and error handling."""
    g = Grid.create_from_input(["ab", "cd"])

    assert g[Position(0, 1)] == "b"
    assert g[1, 0] == "c"

    g[Position(0, 1)] = "X"
    g[1, 0] = "Y"
    assert g[Position(0, 1)] == "X"
    assert g[Position(1, 0)] == "Y"

    with pytest.raises(IndexError):
        _ = g[Position(-1, 0)]

    with pytest.raises(IndexError):
        g[2, 2] = "Z"

    with pytest.raises(TypeError):
        _ = g[(True, False)]


def test_grid_iteration_rows_cols_and_queries() -> None:
    """Test grid iteration, rows/cols generators, and value lookups."""
    g = Grid.create_from_input(["#.#", "..#"])

    assert list(g) == [
        Position(0, 0),
        Position(0, 1),
        Position(0, 2),
        Position(1, 0),
        Position(1, 1),
        Position(1, 2),
    ]
    assert list(g.rows()) == [["#", ".", "#"], [".", ".", "#"]]
    assert list(g.cols()) == [["#", "."], [".", "."], ["#", "#"]]

    assert g.has_value(Position(0, 0), "#")
    assert g.has_value((0, 1), ".")
    assert not g.has_value((0, 0), ".")
    assert not g.has_value((-1, 0), "#")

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


def test_grid_set_positions_and_copy() -> None:
    """Test bulk setting values and shallow vs. deep grid copying."""
    g = Grid.create_from_input(["...", "..."])
    g.set_positions("O", [Position(0, 0), (1, 2)])
    assert g.get_positions("O") == {Position(0, 0), Position(1, 2)}

    # Shallow copy isolates grid structure
    shallow = g.copy()
    shallow[0, 0] = "X"
    assert g[0, 0] == "O"

    # Deep copy isolates nested mutable cell values
    nested = Grid([[[1], [2]]])
    shallow_nested = nested.copy(deep=False)
    deep_nested = nested.copy(deep=True)

    deep_nested[0, 0].append(99)
    assert nested[0, 0] == [1]

    shallow_nested[0, 0].append(42)
    assert nested[0, 0] == [1, 42]


# --------------------------------------------------------------------------------------
# Position Tests
# --------------------------------------------------------------------------------------
def test_position_tuple_interoperability() -> None:
    """Test Position equality, hashing, and unpacking with tuples."""
    pos = Position(2, 3)
    row, col = pos

    assert (row, col) == (2, 3)
    assert pos == (2, 3)
    assert hash(pos) == hash((2, 3))
    assert (2, 3) in {pos}


def test_position_arithmetic() -> None:
    """Test Position addition.

    Test with Trajectory, subtraction, and blocked multiplication.
    """
    p1 = Position(2, 3)
    p2 = Position(5, 1)
    tj = Trajectory(3, -2)

    assert p1 + tj == p2
    assert tj + p1 == p2
    assert p2 - p1 == tj
    assert p2 - (2, 3) == tj

    with pytest.raises(TypeError):
        _ = p1 + (3, -2)  # type: ignore[operator]

    with pytest.raises(TypeError):
        _ = p1 * 3  # type: ignore[operator]

    with pytest.raises(TypeError):
        _ = 3 * p1  # type: ignore[operator]


def test_position_step_and_follow() -> None:
    """Test Position movement via step and follow."""
    pos = Position(2, 3)
    assert repr(pos) == "(2, 3)"
    assert pos.step(Direction.N) == Position(1, 3)
    assert pos.step(Direction.SE, steps=2) == Position(4, 5)
    assert pos.follow(Trajectory(-2, 4)) == Position(0, 7)
    assert pos.follow(Trajectory(-1, 2), steps=2) == Position(0, 7)


def test_position_neighbors() -> None:
    """Test cardinal and 8-way neighbors on a grid."""
    g = Grid.create_from_input(["...", "...", "..."])

    corner = Position(0, 0)
    assert corner.neighbors(g) == {Position(0, 1), Position(1, 0)}
    assert corner.neighbors(g, include_diagonals=True) == {
        Position(0, 1),
        Position(1, 0),
        Position(1, 1),
    }

    center = Position(1, 1)
    assert center.neighbors(g) == {
        Position(0, 1),
        Position(1, 2),
        Position(2, 1),
        Position(1, 0),
    }
    assert len(center.neighbors(g, include_diagonals=True)) == 8


def test_position_get_trajectory() -> None:
    """Test calculating trajectories to Position and tuple targets."""
    pos = Position(5, 5)
    assert pos.get_trajectory_to(Position(0, 0)) == Trajectory(-5, -5)
    assert pos.get_trajectory_to((10, 9)) == Trajectory(5, 4)
    assert pos.get_trajectory_to(Position(-2, 6)) == Trajectory(-7, 1)


# --------------------------------------------------------------------------------------
# Direction Tests
# --------------------------------------------------------------------------------------
def test_direction_classification_and_constants() -> None:
    """Test direction constants, groupings, and trajectory conversion."""
    assert len(DIRECTIONS) == 8
    assert CARDINAL_DIRECTIONS == (
        Direction.N,
        Direction.E,
        Direction.S,
        Direction.W,
    )
    assert DIAGONAL_DIRECTIONS == (
        Direction.NE,
        Direction.SE,
        Direction.SW,
        Direction.NW,
    )
    assert DIAGONAL_DIRECTION_PAIRS == (
        (Direction.NW, Direction.SE),
        (Direction.NE, Direction.SW),
    )
    assert Direction.SE.trajectory == Trajectory(1, 1)


def test_direction_rotate_orthogonal_and_eighth() -> None:
    """Test 90-degree and 45-degree direction rotations."""
    # 90-degree (orthogonal) turns
    assert Direction.N.rotate(clockwise=True, orthogonal=True) == Direction.E
    assert Direction.N.rotate(clockwise=False, orthogonal=True) == Direction.W
    assert Direction.NE.rotate(clockwise=True, orthogonal=True) == Direction.SE

    # 45-degree (eighth) turns
    assert Direction.N.rotate(clockwise=True, orthogonal=False) == Direction.NE
    assert Direction.N.rotate(clockwise=False, orthogonal=False) == Direction.NW
    assert Direction.NW.rotate(clockwise=True, orthogonal=False) == Direction.N


# --------------------------------------------------------------------------------------
# Trajectory Tests
# --------------------------------------------------------------------------------------
def test_trajectory_basics_and_arithmetic() -> None:
    """Test Trajectory repr, negation, unpacking, and arithmetic."""
    tj1 = Trajectory(-1, 3)
    tj2 = Trajectory(4, -2)

    assert repr(tj1) == "Δ(-1, 3)"
    assert -tj1 == Trajectory(1, -3)
    assert tuple(tj1) == (-1, 3)
    assert tj1 + tj2 == Trajectory(3, 1)
    assert tj1 - tj2 == Trajectory(-5, 5)
    assert tj1 * 3 == Trajectory(-3, 9)
    assert 3 * tj1 == Trajectory(-3, 9)


def test_trajectory_rotate_clockwise() -> None:
    """Test 90-degree clockwise trajectory rotation."""
    tj = Trajectory(2, -1)
    assert (tj := tj.rotate()) == Trajectory(-1, -2)
    assert (tj := tj.rotate()) == Trajectory(-2, 1)
    assert (tj := tj.rotate()) == Trajectory(1, 2)
    assert (tj := tj.rotate()) == Trajectory(2, -1)


def test_trajectory_rotate_counterclockwise() -> None:
    """Test 90-degree counterclockwise trajectory rotation."""
    tj = Trajectory(-3, -4)
    assert (tj := tj.rotate(False)) == Trajectory(4, -3)
    assert (tj := tj.rotate(False)) == Trajectory(3, 4)
    assert (tj := tj.rotate(False)) == Trajectory(-4, 3)
    assert (tj := tj.rotate(False)) == Trajectory(-3, -4)


def test_trajectory_rotate_non_orthogonal_raises() -> None:
    """Test non-orthogonal trajectory rotation raises NotImplementedError."""
    tj = Trajectory(1, 2)
    with pytest.raises(NotImplementedError):
        tj.rotate(orthogonal=False)


# --------------------------------------------------------------------------------------
# Cursor Tests
# --------------------------------------------------------------------------------------
def test_cursor_defaults_and_repr() -> None:
    """Test Cursor default direction behavior and string formatting."""
    pos = Position(1, 2)

    c_default = Cursor(pos)
    c_dir = Cursor(pos, direction=Direction.E)
    c_tj = Cursor(pos, trajectory=Trajectory(2, -1))
    c_both = Cursor(pos, direction=Direction.E, trajectory=Trajectory(2, -1))
    assert c_default.direction == Direction.N
    assert repr(c_default) == "Cursor((1, 2), N)"
    assert repr(c_dir) == "Cursor((1, 2), E)"
    assert repr(c_tj) == "Cursor((1, 2), Δ(2, -1))"
    assert repr(c_both) == "Cursor((1, 2), E, Δ(2, -1))"


def test_cursor_movement_and_immutability() -> None:
    """Test Cursor movement, rotation, setters, and immutability."""
    start = Cursor(Position(5, 5), direction=Direction.N, trajectory=Trajectory(1, 2))
    moved = start.step(3)
    assert moved == Cursor(
        Position(2, 5), direction=Direction.N, trajectory=Trajectory(1, 2)
    )
    assert start.position == Position(5, 5)  # Original stays unchanged
    turned = start.rotate(clockwise=False, orthogonal=False)
    assert turned.direction == Direction.NW
    assert start.direction == Direction.N
    redirected = start.set_direction(Direction.W)
    assert redirected.direction == Direction.W
    assert start.direction == Direction.N
    new_tj = start.set_trajectory(Trajectory(-1, -1))
    assert new_tj.trajectory == Trajectory(-1, -1)
    assert start.trajectory == Trajectory(1, 2)
    followed = start.follow(steps=2)
    assert followed.position == Position(7, 9)
    ad_hoc_followed = start.follow(Trajectory(-2, 0))
    assert ad_hoc_followed.position == Position(3, 5)


def test_cursor_missing_optional_attributes_raise() -> None:
    """Test Cursor operations raise ValueError when direction/trajectory is missing."""
    pos = Position(0, 0)
    dir_only = Cursor(pos, direction=Direction.S)
    tj_only = Cursor(pos, trajectory=Trajectory(1, 1))
    with pytest.raises(ValueError, match="trajectory"):
        dir_only.follow()
    with pytest.raises(ValueError, match="direction"):
        tj_only.step()
    with pytest.raises(ValueError, match="direction"):
        tj_only.rotate()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
