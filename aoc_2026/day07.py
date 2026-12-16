#!/usr/bin/env python3
"""Advent of Code 2026 - Day 7.

https://adventofcode.com/2026/day/7
"""

from __future__ import annotations

import dataclasses
from collections import defaultdict
from typing import Any, Protocol

from utils.aoc_helpers import get_data, solve_samples


# ==============================================================================
# MAIN SOLVER
# ==============================================================================
def solve(part: int, data: list[str], data_label: str | None = None) -> tuple[int, int]:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {part} ({data_label})...")
    instruction_delimiter = " is "
    for line in data:
        if instruction_delimiter in line:
            k, v = line.strip().split(instruction_delimiter, 1)
            LOCATION_INSTRUCTIONS[k].append(parse_instruction(v))
    if part == 1:
        return part1()
    return part2()


def parse_instruction(raw: str) -> Instruction:
    """Parse the raw string into an instruction."""
    at_keyword = "at "
    from_keyword = " from "
    between_keyword = "between "
    if raw.startswith(at_keyword):
        row, col = raw[len(at_keyword) :].split(",", 1)
        return AtInstruction((int(row), int(col)))
    if from_keyword in raw:
        deltas_str, reference = raw.split(from_keyword, 1)
        row_delta, col_delta = deltas_str.split(",", 1)
        return FromInstruction(int(row_delta), int(col_delta), reference)
    if between_keyword in raw:
        return BetweenInstruction(*raw[len(between_keyword) :].split(" and ", 1))
    raise ValueError("Invalid instruction")


# ==============================================================================
# PART 1
# ==============================================================================
def part1() -> tuple[int, int]:
    """Solution for part 1."""
    shovel_instructions = LOCATION_INSTRUCTIONS["SHOVEL"][0]
    if shovel_instructions is not None:
        shovel_coordinates = shovel_instructions.get_coordinates()
        if shovel_coordinates:
            return shovel_coordinates
    return (0, 0)


# ==============================================================================
# PART 2
# ==============================================================================
def part2() -> tuple[int, int]:
    """Solution for part 2."""
    return (0, 0)


# ==============================================================================
# INSTRUCTION PROTOCOL AND CLASSES
# ==============================================================================
class Instruction(Protocol):
    """Instructions to resolve a location's absolute position."""

    coordinates: tuple[int, int]

    def get_coordinates(
        self, coord_map: dict[str, tuple[int, int]] | None = None
    ) -> tuple[int, int] | None:
        """Get or generate the instruction's coordinates."""
        ...

    def get_reference_coordinates(
        self, reference: str, coord_map: dict[str, tuple[int, int]] | None = None
    ) -> tuple[int, int] | None:
        """Look for an arbitrary location's coordinates."""
        if coord_map is not None and reference in coord_map:
            return coord_map.get(reference)
        if reference in LOCATION_INSTRUCTIONS:
            for i in LOCATION_INSTRUCTIONS[reference]:
                ref_coords = i.get_coordinates()
                if ref_coords:
                    return ref_coords
        return None


@dataclasses.dataclass(frozen=True)
class AtInstruction(Instruction):
    """At instruction - location is simply the given coordinates."""

    coordinates: tuple[int, int]

    def get_coordinates(
        self, coord_map: dict[str, tuple[int, int]] | None = None
    ) -> tuple[int, int]:
        """Resolve the location."""
        return self.coordinates


@dataclasses.dataclass(unsafe_hash=True)
class FromInstruction(Instruction):
    """Relative instruction: coordinates are relative to another location."""

    row_delta: int
    col_delta: int
    reference: str
    coordinates: tuple[int, int] = dataclasses.field(
        default_factory=tuple[int, int],
        init=False,
        repr=False,
        compare=False,
        hash=False,
    )

    def get_coordinates(
        self, coord_map: dict[str, tuple[int, int]] | None = None
    ) -> tuple[int, int] | None:
        """Resolve the location."""
        if self.coordinates:
            return self.coordinates

        # Look for the referenced location in the LOCATION_INSTRUCTIONS table.
        ref_coords = self.get_reference_coordinates(self.reference, coord_map)

        if ref_coords is None:
            return None

        ref_row, ref_col = ref_coords
        self.coordinates = ref_row + self.row_delta, ref_col + self.col_delta
        return self.coordinates


@dataclasses.dataclass(unsafe_hash=True)
class BetweenInstruction(Instruction):
    """Between instruction.

    location is exactly between the two locations. If
    two of three location coordinates are known, calculate the third.
    """

    reference1: str
    reference2: str
    coordinates: tuple[int, int] = dataclasses.field(
        default_factory=tuple[int, int],
        init=False,
        repr=False,
        compare=False,
        hash=False,
    )

    def get_coordinates(
        self, coord_map: dict[str, tuple[int, int]] | None = None
    ) -> tuple[int, int] | None:
        """Resolve the location."""
        ref1_coords = self.get_reference_coordinates(self.reference1, coord_map)
        ref2_coords = self.get_reference_coordinates(self.reference2, coord_map)

        if self.coordinates:
            # Ensure that both referenced coordinates are set.
            self.verify_references(ref1_coords, ref2_coords)
            return self.coordinates

        if ref1_coords and ref2_coords:
            r1, c1 = ref1_coords
            r2, c2 = ref2_coords
            self.coordinates = (r1 + r2) // 2, (c1 + c2) // 2
            return self.coordinates

        return None

    def verify_references(self, ref1_coords, ref2_coords) -> None:
        """Verify that the locations referenced have coordinates.

        Given that the current location's coordinates are known, make sure that the
        references have correct coordinates (calculated using the one known reference
        coordinate with this coordinate).
        """
        if (ref1_coords is None and ref2_coords is None) or (
            ref1_coords and ref2_coords
        ):
            return
        if not ref1_coords:
            assert ref2_coords
            for i in LOCATION_INSTRUCTIONS[self.reference1]:
                i.coordinates = self.calculate_missing_coordinates(ref2_coords)
        if not ref2_coords:
            assert ref1_coords
            for i in LOCATION_INSTRUCTIONS[self.reference2]:
                i.coordinates = self.calculate_missing_coordinates(ref1_coords)

    def calculate_missing_coordinates(
        self, ref_coords: tuple[int, int]
    ) -> tuple[int, int] | None:
        """Calculate the missing coordinate.

        Calculate the coordinate mirrored across the current location's coordinates
        based on the reference coordinates.
        """
        if self.coordinates:
            x, y = self.coordinates
            rx, ry = ref_coords
            return (2 * x - rx, 2 * y - ry)
        return None


# ==============================================================================
# SCRIPT EXECUTION
# ==============================================================================
SOLVE_PART = 1
LOCATION_INSTRUCTIONS = defaultdict(list)


def main() -> Any:
    """Run the code to find the solution."""
    test_problem_samples()
    answer = solve(SOLVE_PART, *get_data())
    return f"{answer[0]},{answer[1]}"


def test_problem_samples() -> None:
    """Verify the given problem examples."""
    part1_cases = {1: (10185, 13797)}
    part2_cases = {}
    solve_samples(solve, part1_cases, part2_cases)


if __name__ == "__main__":
    print(main())
