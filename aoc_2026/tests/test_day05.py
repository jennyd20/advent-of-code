"""Test day 05 solution code."""

import aoc_2026.day05 as x

# ==============================================================================
# BUTTON PUSHING
# ==============================================================================
# Append
val = "3"
val = x.push_button(val, "[0]")
assert val == "30"

val = "0"
val = x.push_button(val, "[0]")
assert val == "0"

val = "0"
val = x.push_button(val, "[5]")
assert val == "5"

# Multiplication
val = "0"
val = x.push_button(val, "[*5]")
assert val == "0"

val = "0"
val = x.push_button(val, "[*0]")
assert val == "0"

val = "5"
val = x.push_button(val, "[*0]")
assert val == "0"

# Division
val = "0"
val = x.push_button(val, "[/3]")
assert val == "0"

val = "2"
val = x.push_button(val, "[/3]")
assert val == "0"

errors = []
try:
    val = "5"
    val = x.push_button(val, "[/0]")
    assert val == "5"
except ZeroDivisionError as e:
    errors.append("This is fine.")
assert len(errors) == 1

# Convert
val = "0"
val = x.push_button(val, "[0->5]")
assert val == "5"

val = "3"
val = x.push_button(val, "[1->5]")
assert val == "3"

val = "2"
val = x.push_button(val, "[2->3]")
assert val == "3"

val = "22"
val = x.push_button(val, "[2->3]")
assert val == "33"

val = "1232123"
val = x.push_button(val, "[3->9]")
assert val == "1292129"

val = "1232123"
val = x.push_button(val, "[1->0]")
assert val == "232023"

val = "2203232256"
val = x.push_button(val, "[2->0]")
assert val == "3030056"

val = "105"
val = x.push_button(val, "[1->0]")
assert val == "5"

# Octal
val = "2203232256"
val = x.push_button(val, "[oct]")
assert val == "20324524000"

val = "0"
val = x.push_button(val, "[oct]")
assert val == "0"

val = "8"
val = x.push_button(val, "[oct]")
assert val == "10"

val = "9"
val = x.push_button(val, "[oct]")
assert val == "11"

# Backspace
val = "9"
val = x.push_button(val, "[bksp]")
assert val == "0"

val = "0"
val = x.push_button(val, "[bksp]")
assert val == "0"

val = "0"
val = x.push_button(val, "[9]")
val = x.push_button(val, "[bksp]")
val = x.push_button(val, "[bksp]")
assert val == "0"

val = "0"
val = x.push_button(val, "[9]")
val = x.push_button(val, "[bksp]")
val = x.push_button(val, "[8]")
val = x.push_button(val, "[8->0]")
val = x.push_button(val, "[bksp]")
assert val == "0"


ans = x.solve(2, ["[2] [*3] [/2] [bksp]"])
assert ans == 23144731

ans = x.solve(2, ["[5] [*2] [oct] [5->1]"])
assert ans == 21230520

ans = x.solve(2, ["[1] [0] [oct] [1->0] [bksp]"])
assert ans == 6874358

ans = x.solve(2, ["[7] [/3] [oct] [7->2] [bksp]"])
assert ans == 19341779
