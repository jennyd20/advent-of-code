#!/usr/bin/env python3
"""Advent of Code 2026 - Day 5.

https://adventofcode.com/2026/day/5
"""

import itertools

from utils.aoc_helpers import get_data, solve_samples


# ======================================================================================
# MAIN_SOLVER
# ======================================================================================
def solve(part: int, data: list[str], data_label: str | None = None) -> int | None:
    """Solve the day's Advent of Code problem."""
    if data_label:
        print(f"Running Part {part} ({data_label})...")
    # Data input for this puzzle is a single line
    buttons = data[0].split(" ")
    return calculate_total(part, buttons)


def calculate_total(part: int, buttons: list[str]) -> int:
    """Calculate the total sum of values from the available buttons."""
    all_values = set("0")
    unchecked_values = set(all_values)  # Value starts at 0 Iterator length changes from
    # part_1 and part_2
    button_iterator = range(3) if part == 1 else itertools.count(1)

    for _ in button_iterator:
        # Apply all buttons to the set of numbers that have not yet been checked.
        returned_values = generate_new_values(unchecked_values, buttons, part)
        # Check to see if there were any new numbers generated
        new_nums = returned_values - all_values
        # If there are new numbers, save them for the next iteration. Add all new values
        # to the list of values to sum.
        if len(new_nums) != 0:
            unchecked_values = new_nums
            all_values |= new_nums
        else:
            break
    return sum(int(v) for v in all_values)


def generate_new_values(
    unchecked_nums: set[str], buttons: list[str], part: int
) -> set[str]:
    """Generate new values.

    Using the set of numbers that haven't had a button applied to them, get the list of
    new values generated when they have been button-ed.
    """
    PART_2 = 2
    PART_2_MAX_DIGITS = 4
    values = set()
    for num in unchecked_nums:
        for button in buttons:
            new_value = push_button(num, button)
            # Don't include values if it's part 2 and the value is more than 4 digits.
            if not (part == PART_2 and len(new_value) > PART_2_MAX_DIGITS):
                values.add(new_value)
    return values


def push_button(val: str, button: str) -> str:
    """Return the value generated after pushing the button."""
    instruction = button[1:-1]
    new_val = ""

    # Button is a digit, append.
    if instruction.isdigit():
        new_val = val + instruction
    # Button is multiply, multiply by the given number
    elif instruction.startswith("*"):
        new_val = str(int(val) * int(instruction[1:]))
    # Button is divide, divide by the given number.
    elif instruction.startswith("/"):
        new_val = str(int(val) // int(instruction[1:]))
    # Button is convert, swap all instances of the first digit with the second.
    elif "->" in instruction:
        a, b = instruction.split("->", maxsplit=1)
        new_val = str.lstrip(val.replace(a, b), "0")
    # Button is oct, convert value to octal representation.
    elif instruction == "oct":
        new_val = f"{int(val):o}"
    # Button is backspace, delete rightmost digit.
    elif instruction == "bksp":
        new_val = val[:-1] if len(val) > 1 else "0"
    else:
        raise ValueError(f"Button not recognized: {button}")

    # Remove leading zeroes and make sure the string is non-empty.
    new_val = str.lstrip(new_val, "0")
    return new_val if len(new_val) > 0 else "0"


# ======================================================================================
# SCRIPT EXECUTION
# ======================================================================================
SOLVE_PART = 2


def main() -> int | None:
    """Run the code to find the solution."""
    test_problem_samples()
    return solve(SOLVE_PART, *get_data())


def test_problem_samples() -> None:
    """Verify the given problem examples."""
    # Cases are built as a dictionary of [sample number, expected answer].
    part_1_cases = {1: 4268}
    part_2_cases = {1: 35332647}
    solve_samples(solve, part_1=part_1_cases, part_2=part_2_cases)


if __name__ == "__main__":
    print(main())


# ======================================================================================
# NOTES
# ==============================================================================
# First approach was to generate each button combination and then get the values
# for each combination applied from scratch. This became infeasible for part 2,
# where there can be any number of buttons pressed.

# Observation: for a given value, a single button press will mutate it to a
# different value. It doesn't matter how many instructions it took to get to
# that first value. The mutated value has either already been seen (so this
# button path will never produce more unique inputs), or there's a new value to
# process with the buttons.


# def solve1(part: int, data: list[str], data_label: str | None = None) -> int | str:
#     """Solve the day's Advent of Code problem."""
#     if data_label:
#         print(f"Running Part {part} ({data_label})...")
#     # Data input for this puzzle is a single line
#     line = data[0]

#     unique_nums = set()
#     all_buttons = line.split(" ")
#     # Get all combinations of 1-3 (for part 1) or all (for part 2) instructions
#     # in the list
#     max_instructions = 3 if part == 1 else len(all_buttons)
#     for i in range(1, max_instructions + 1):
#         # Get all unique sets of instructions of the given size
#         print(f"\nInstruction set of size {i}")
#         for button_combo in itertools.product(all_buttons, repeat=i):
#             unique_nums.add(run_instructions(part, button_combo))
#         print(f"Num unique numbers: {len(unique_nums)}")
#         print(f"{sorted(unique_nums)}")

#     return sum(int(x) for x in unique_nums)


# def run_instructions(
#     part: int, button_combos: tuple[str, ...], starting_val="0"
# ) -> str:
#     """Return the value obtained after running the instructions."""
#     val = starting_val
#     for button in button_combos:
#         new_val = push_button(val, button)
#         # In part 1, always use the new value. In part 2, only use the new
#         # value if there are 4 or fewer digits.
#         if part == 2 and len(new_val) > 4:
#             # print(f"Part 2, new_val is too long: {new_val=}, Use old val: {val=}")
#             pass
#         else:
#             val = new_val
#     return val
