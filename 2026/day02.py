#!/usr/bin/env python3
"""
Advent of Code 2026 - Day 2
https://adventofcode.com/2026/day/2
"""

from pathlib import Path


# ==============================================================================
# MAIN SOLVER
# ==============================================================================
def solve(problem_part: int, data: list[str], data_label: str = "") -> int:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {problem_part} ({data_label})...")
    # No multiline input, convert the list of size 1 to a single string.
    data_str = data[0]
    # Waypoints are roygbvroygbv...
    waypoints = "roygbv"
    if problem_part == 1:
        return part1(data_str, waypoints)
    return part2(data_str, waypoints)


# ==============================================================================
# PART 1
# ==============================================================================
def part1(data: str, waypoints: str) -> int:
    """Solution for part 1."""
    # Calculate the total distance of waypoint traversal with the input data.
    # Keep a mapping of distances between two points. If not present, calculate
    # and add it.
    distance_map = {}
    current_wp = waypoints[0]
    total_distance = 0
    for next_wp in data:
        total_distance += get_distance(current_wp, next_wp, distance_map, waypoints)
        current_wp = next_wp
    return total_distance


def get_distance(
    point1: str, point2: str, distance_map: dict[tuple[str, str], int], waypoints: str
) -> int:
    """Get the distance from point1 to point2"""
    key = (point1, point2)
    # Add it to the dictionary map if it isn't already there.
    if key not in distance_map:
        distance_map[key] = calculate_distance(point1, point2, waypoints)
    return distance_map[key]


def calculate_distance(point1: str, point2: str, waypoints: str) -> int:
    """Return the distance (number of steps) from point1 to point2."""
    p1_idx = waypoints.index(point1)
    p2_idx = waypoints.index(point2)
    n = len(waypoints)
    return n if p1_idx == p2_idx else (p2_idx - p1_idx) % n


# ==============================================================================
# PART 2
# ==============================================================================
def part2(data: str, waypoints: str):
    """Solution for part 2."""
    # Using all the positions in the input (not in given order), find the one
    # that is furthest from the current point. Return the sum of these maximized
    # values.
    wp_options_map = {}
    current_wp = waypoints[0]
    total_distance = 0
    while len(data) > 0:
        wp_options = get_wp_options(current_wp, wp_options_map, waypoints)
        for i in range(len(wp_options) - 1, -1, -1):
            next_wp = wp_options[i]
            match_idx = data.find(next_wp)
            if match_idx < 0:
                continue
            total_distance += i + 1
            data = data[:match_idx] + data[match_idx + 1 :]
            current_wp = next_wp
            break
    return total_distance


def get_wp_options(point: str, wp_options_map: dict[str, str], waypoints: str):
    """For a given waypoint, return a string of following waypoints up until
    the given point is repeated (so index 0 is 1 away from the point, etc.)."""
    if point not in wp_options_map:
        point_idx = waypoints.index(point)
        wp_options_map[point] = "".join(
            waypoints[point_idx + 1 :] + waypoints[: point_idx + 1]
        )
    return wp_options_map[point]


# ==============================================================================
# SCRIPT EXECUTION
# ==============================================================================
PROBLEM_PART = 1
SAMPLE_NUM = 1  # Set to none for actual input, set to 1+ for sample*.txt


def main(
    problem_part: int = PROBLEM_PART,
    sample_num: int = SAMPLE_NUM,
) -> str | int:
    """Run the code to find the solution."""
    # Check the examples given in the problem set.
    # verify_examples()
    return solve(problem_part, *get_data(sample_num))


def verify_examples():
    """Verify the given problem examples."""
    assert solve(1, *get_data(1)) == 16
    assert solve(1, *get_data(2)) == 11
    assert solve(1, *get_data(3)) == 30
    assert solve(1, *get_data(4)) == 35
    assert solve(2, *get_data(5)) == 32
    assert solve(2, *get_data(6)) == 33
    assert solve(2, *get_data(7)) == 55
    assert solve(2, *get_data(8)) == 103


def get_data(
    sample_num: int = SAMPLE_NUM,
    input_dir: Path = Path(__file__).resolve().parent
    / "input",  # Default input directory
) -> tuple[list, str]:
    """Return the contents of a file and a label describing its origin."""
    filename, data_label = (
        (f"day02_sample{sample_num}.txt", f"sample {sample_num}")
        if sample_num
        else ("day02_input.txt", "personalized")
    )
    return (input_dir / filename).read_text(
        encoding="utf-8"
    ).strip().splitlines(), data_label


if __name__ == "__main__":
    print(main())


# ==============================================================================
# ALTERNATIVE APPROACHES
# ==============================================================================
# ### Part 1

# # Initial approach: calculate all distances from one point to another first
# # and put it in a dictionary, then follow the data path.
# def part1(data: list | str, waypoints: list[str]):
#     """Solution for part 1."""
#     data=list[data]
#     distance_map = create_distance_map(waypoints)
#     # Calculate the total distance of waypoint traversal with the input data.
#     wp = waypoints[0]  # Starting waypoint
#     distance = 0
#     for i in data:
#         distance += distance_map[(wp, i)]
#         wp = i
#     return distance


# def create_distance_map(waypoints: str) -> dict[tuple, int]:
#     """Create a dictionary that maps a (start, end) tuple to the distance
#     between those two points."""
#     # Process against two sets of points to simplify distance calculations.
#     points = waypoints + waypoints
#     repeat_len = 6
#     distance_map = {}
#     for i in range(repeat_len):
#         j = i + 1
#         while j < i + repeat_len + 1:
#             distance_map[points[i], points[j]] = j - i
#             j += 1
#     return distance_map


# ### Part 2
# # Initial approach: for a given point, create a string of all the possible steps
# # and see which furthest step was in the possible data options. Regenerate the
# # options string after every step.
# def part2(data: str | str, waypoints: list[str]):
#     """Solution for part 2."""
#     max_distance_data = []  # New data instructions
#     original_data = list(list(data))
#     total_distance = 0
#     wp_len = len(waypoints)
#     idx = 0
#     # Reverse the waypoints, so that iteration finds things that are further
#     # away first.
#     waypoints.reverse()
#     # Move the furthest location to the front of the list (so r comes before v)
#     waypoints = cycle_reverse_waypoints(waypoints, 1)
#     # Find the character furthest away from the current one that's in the old
#     # data list
#     while original_data:
#         # Walk through the furthest-to-nearest waypoints list. If a waypoint is
#         # found that is in the original data, that one is the next furthest
#         # instruction.
#         wp_value = waypoints[idx]
#         if wp_value in original_data:
#             step_distance = wp_len - idx
#             total_distance += step_distance
#             original_data.remove(wp_value)
#             max_distance_data.append(wp_value)
#             # After finding a matching instruction, reset the waypoints list
#             # so the most recent match is first and reset the index back to 0.
#             waypoints = cycle_reverse_waypoints(waypoints, step_distance % wp_len)
#             idx = 0
#         # If there was no match, advance the index and try again.
#         elif idx < wp_len - 1:
#             idx += 1
#         # Otherwise, this instruction is no longer valid. Cycle the waypoints
#         # and restart.
#         else:
#             print("Something weird just happened...")
#             return None

#     # print(max_distance_data)
#     return total_distance


# def cycle_reverse_waypoints(waypoints, idx):
#     """Cycle the list so the specified idx is the first item."""
#     # Forward
#     # return waypoints[idx:] + waypoints[:idx]
#     return waypoints[idx * -1 :] + waypoints[: idx * -1]
