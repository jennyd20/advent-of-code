#!/usr/bin/env python3
"""
Advent of Code 2026 - Day 1
https://adventofcode.com/2026/day/1
"""

from pathlib import Path
from collections import Counter
import math


def solve(data, problem_part):
    """Process the data for the problem."""
    if problem_part == 1:
        return part1(data)
    return part2(data)


def part1(data):
    """Solution for part 1."""
    # Find the three MOST common number occurances and multiply them together
    # Count the occurances of each value
    counts = Counter(data)
    top_3 = counts.most_common(3)
    return math.prod(int(i[0]) for i in top_3)


def part2(data):
    """Solution for part 2."""
    # Find the three LEAST common number occurances and multiply them together
    counts = Counter(data)
    # items = list(counts.items())
    # items.sort(reverse=True)
    desc_counts = sorted(counts.items(), key=lambda i: i[1])
    # descending = counts.items().sort(reverse=True)
    return math.prod(int(i[0]) for i in desc_counts[:3])


########### SCRIPT EXECUTION ###########

INPUT_DIR = Path(__file__).parent / "input"

PROBLEM_PART = 2
SAMPLE_NUM = 0  # Set to none for actual input, otherwise can reference
# sample2.txt or others as needed.


def main(problem_part=PROBLEM_PART, sample_num=SAMPLE_NUM, input_dir=INPUT_DIR):
    """Load the chosen input file and run the requested puzzle part."""
    filename = f"day01_sample{sample_num}.txt" if sample_num else "day01_input.txt"
    data = (input_dir / filename).read_text(encoding="utf-8").strip().splitlines()

    label = f"sample {sample_num}" if sample_num else "personalized"
    print(f"Running Part {problem_part} ({label}):")
    return solve(data, problem_part)


if __name__ == "__main__":
    print(main())
