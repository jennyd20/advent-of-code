#!/usr/bin/env python3
"""Advent of Code 2026 - Day 6.

https://adventofcode.com/2026/day/6
"""

from __future__ import annotations

from collections import defaultdict

from utils.aoc_helpers import get_data, solve_samples


# ======================================================================================
# MAIN SOLVER
# ======================================================================================
def solve(part: int, data: list[str], data_label: str | None = None) -> int | str:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {part} ({data_label})...")
    light_map = process_input(data)
    if part == 1:
        return part_1(light_map)
    return part_2(light_map)


def process_input(data: list[str]) -> dict[str, set[str]]:
    """Process the raw input.

    Convert the raw input to a dictionary of light ids to a set of the ids of its
    neighbors.
    """
    lights = defaultdict(set)
    for line in data:
        light_id, neighbors = line.split("-")
        neighbor_list = neighbors.split(",")
        lights[light_id].update(neighbor_list)
        for n in neighbor_list:
            lights[n].add(light_id)
    return dict(lights)


# --------------------------------------------------------------------------------------
# # process_input v1
# def process_input(data: list[str]) -> dict[str, Light]:
#     """Convert the raw input into a dictionary of ids and light objects."""
#     lights = {}
#     for line in data:
#         light_id, neighbors = line.split("-")
#         neighbor_list = neighbors.split(",")
#         # Ensure all the listed lights are accounted for
#         for l in [light_id] + neighbor_list:
#             if l not in lights:
#                 lights[l] = Light(l)
#                 # Add connections between this light and its neighbors.
#                 light = lights[light_id]
#                 for n in neighbor_list:
#                     neighbor = lights[n]
#                     light.add_neighbor(neighbor)
#                     neighbor.add_neighbor(light)
#     return lights


# @dataclasses.dataclass(frozen=True)
# class Light[T]:
#     """Light class."""

#     light_id: str
#     neighbors: set[Light] = dataclasses.field(
#         default_factory=set, compare=False, hash=False
#     )

#     def __repr__(self) -> str:
#         """String representation of a light."""
#         neighbor_ids = [n.light_id for n in self.neighbors]
#         return f"Id {self.light_id!r} [neighbors: {' '.join(neighbor_ids)}]"

#     def add_neighbor(self, neighbor):
#         """Add a light as a neighbor."""
#         self.neighbors.add(neighbor)

#     def num_neighbors(self):
#         """Returns the light's number of neighbors."""
#         return len(self.neighbors)


# ======================================================================================
# PART 1
# ======================================================================================
def part_1(light_map: dict[str, set[str]]) -> int | str:
    """Solution for part 1."""
    # Search for a light that has four neighbors. If there is more than one, eliminate
    # the edge lights and check again until a single light is found.
    NUM_NEIGHBORS_MIDDLE = 4
    while True:
        middle_lights = set()
        edge_lights = set()
        for light_id, neighbors in light_map.items():
            if len(neighbors) == NUM_NEIGHBORS_MIDDLE:
                middle_lights.add(light_id)
            else:
                edge_lights.add(light_id)
        if len(middle_lights) == 1:
            return int(middle_lights.pop())
        else:
            for light in edge_lights:
                edge_neighbors = light_map[light]
                del light_map[light]
                for n in edge_neighbors:
                    light_map[n].remove(light)
        if len(light_map) < 1:
            raise ValueError("Something went wrong.")


# ======================================================================================
# PART 2
# ======================================================================================
def part_2(light_map: dict[str, set[str]]) -> int | str:
    """Solution for part 2."""
    # Turn the light map's values into a list of the neighbors and coordinates. value[0]
    # are neighbors and value[1] are coords.
    light_grid = {k: [v.copy(), None] for k, v in light_map.items()}

    # Assign initial coordinates from the problem.
    set_coordinates("1", (47, 30), light_grid)
    set_coordinates("2", (29, 59), light_grid)
    set_coordinates("3", (56, 35), light_grid)

    # Find a chain between (1,2), (1,3), and (2,3) and fill out those coords.

    return 0


def set_coordinates(light_id, light_coords, light_map):
    """Add coordinates for the id to the map."""
    light = light_map[light_id]
    light[1] = light_coords


# ======================================================================================
# SCRIPT EXECUTION
# ======================================================================================
SOLVE_PART = 1


def main() -> int | str | None:
    """Run the code to find the solution."""
    test_problem_samples()
    return solve(SOLVE_PART, *get_data())


def test_problem_samples() -> None:
    """Verify the given problem examples."""
    part_1_cases = {1: 6}
    part_2_cases = {}
    solve_samples(solve, part_1_cases, part_2_cases)


if __name__ == "__main__":
    print(main())
