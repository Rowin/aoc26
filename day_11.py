import copy
import dataclasses
import enum
import re
from typing import Literal, cast, TypeAlias
import time


class Instruction:
    PATTERN = re.compile(
        r"acc = (?P<left>acc|-?\d+) (?P<sign>[+-]) (?P<right>acc|-?\d+)(?P<condition> if acc (?P<op>[<>]) (?P<limit>-?\d+))?"
    )

    def __init__(self, instruction: str):
        m = cast(re.Match[str], re.match(self.PATTERN, instruction))

        if m.group("sign") == "+":
            fact = int(m.group("right"))

            def revert(interval: Interval):
                return __sub__(interval, fact)

        else:
            fact = int(m.group("left"))

            def revert(interval: Interval):
                return __neg__(__sub__(interval, fact))

        self.revert = revert

        self.has_condition = False
        if m.group("condition"):
            self.has_condition = True
            self.limit = int(m.group("limit"))
            self.op: Literal["<", ">"] = cast(Literal["<", ">"], m.group("op"))
            if self.op == "<":

                def condition(interval: Interval):
                    return __lt__(interval, self.limit)

            else:

                def condition(interval: Interval):
                    return __gt__(interval, self.limit)

            self.condition = condition


Interval: TypeAlias = tuple[int, int]


def __contains__(interval: Interval, other: int):
    return interval[0] <= other <= interval[1]


def __sub__(interval: Interval, other: int):
    return (interval[0] - other, interval[1] - other)


def __neg__(interval: Interval):
    return (-interval[1], -interval[0])


def __lt__(interval: Interval, other: int):
    return interval[1] < other


def __gt__(interval: Interval, other: int):
    return interval[0] > other


def split(interval: Interval, limit: int, op: Literal["<", ">"]):
    if op == "<":
        if interval[0] == limit:
            return None, (limit, interval[1])
        return (interval[0], limit - 1), (limit, interval[1])
    else:
        if interval[1] == limit:
            return None, (interval[0], limit)
        return (limit + 1, interval[1]), (interval[0], limit)


assert split((0, 10), 5, "<") == ((0, 4), (5, 10))
assert split((0, 10), 5, ">") == ((6, 10), (0, 5))


def clean_intervals(intervals: list[Interval]):
    class BoundaryType(enum.IntEnum):
        LEFT = 0
        RIGHT = 1

    boundaries_set: set[tuple[int, BoundaryType]] = set()
    for interval in intervals:
        boundaries_set.add((interval[0], BoundaryType.LEFT))
        boundaries_set.add((interval[1], BoundaryType.RIGHT))

    boundaries: list[tuple[int, BoundaryType]] = sorted(sorted(boundaries_set, key=lambda t: t[1]), key=lambda t: t[0])

    opening_count = 1
    new_boundaries: list[tuple[int, BoundaryType]] = [(boundaries[0][0], BoundaryType.LEFT)]
    for boundary, _type in boundaries[1:]:
        if _type == BoundaryType.LEFT:
            if opening_count == 0:
                new_boundaries.append((boundary, BoundaryType.LEFT))
            opening_count += 1
        else:
            opening_count -= 1
            if opening_count == 0:
                new_boundaries.append((boundary, BoundaryType.RIGHT))

    merged_intervals = [new_boundaries[0]]
    for right, left in zip(new_boundaries[1::2], new_boundaries[2::2]):
        if right[0] + 1 == left[0]:
            continue

        merged_intervals.append(right)
        merged_intervals.append(left)

    merged_intervals.append(new_boundaries[-1])

    return [(left[0], right[0]) for left, right in zip(merged_intervals[::2], merged_intervals[1::2])]


assert clean_intervals([(0, 3), (1, 4)]) == [(0, 4)]
assert clean_intervals([(0, 4), (1, 2)]) == [(0, 4)]
assert clean_intervals([(0, 4), (6, 9)]) == [
    (0, 4),
    (6, 9),
]
assert clean_intervals([(0, 2), (3, 4), (5, 7), (9, 11)]) == [
    (0, 7),
    (9, 11),
]


def merge_intervals(intervals: list[Interval]):
    intervals.sort(key=lambda i: i[0])

    merged_intervals: list[Interval] = []
    current_interval = intervals[0]
    for interval in intervals[1:]:
        if interval[0] <= current_interval[1] + 1:
            current_interval = current_interval[0], max(interval[1], current_interval[1])

        else:
            merged_intervals.append(current_interval)
            current_interval = interval

    merged_intervals.append(current_interval)

    return merged_intervals


assert merge_intervals([(0, 3), (1, 4)]) == [(0, 4)]
assert merge_intervals([(0, 4), (1, 2)]) == [(0, 4)]
assert merge_intervals([(0, 4), (6, 9)]) == [
    (0, 4),
    (6, 9),
]
assert merge_intervals([(0, 2), (3, 4), (5, 7), (9, 11)]) == [
    (0, 7),
    (9, 11),
]


with open("input_11.txt", "r") as f:
    instructions = [Instruction(line) for line in f]

intervals: list[Interval] = [(2026, 2026)]
for i, instruction in enumerate(reversed(instructions)):
    start_time = time.time_ns()
    new_intervals: list[Interval] = []
    if not instruction.has_condition:
        # If the instruction does not contain a condition, we can simply reverse the instruction
        new_intervals = [instruction.revert(interval) for interval in intervals]

    else:
        for interval in intervals:
            if instruction.condition(interval):
                # If the interval entirely respect the condition, the initial interval have to respect it too.
                # If the initial interval didn't respect (even partially) the condition, then it won't go
                # through the instruction and won't respect the condition after it.
                new_intervals.append(instruction.revert(interval))

            else:
                # If the interval doesn't fully respect the condition... If some part of it respect the condition, we can use the same reasoning as before: this part respected the condition before the instruction
                # The other part... Either didn't respect the condition before instruction (1). Or respected it but was shifted outside the condition after instruction (2)
                # For case (1) we should add it as an output
                # For case (2) ... revert the whole part of the interval and keep the part that respect the condition
                # So in the end :
                #  - Revert the instruction on the part of the interval that satisfy the condition, if any
                #  - Keep a copy of the part of the interval that doesn't satisfy the condition
                #  - Revert the part of the interval that doesn't respect the condition. Keep the reverted part that satisfy the condition

                if __contains__(interval, instruction.limit):
                    valid, invalid = split(interval, instruction.limit, instruction.op)
                    if valid:
                        new_intervals.append(instruction.revert(valid))
                    interval = invalid

                new_intervals.append((interval[0], interval[1]))
                interval = instruction.revert(interval)
                if instruction.condition(interval):
                    new_intervals.append(interval)
                elif __contains__(interval, instruction.limit):
                    valid, _ = split(interval, instruction.limit, instruction.op)
                    if valid:
                        new_intervals.append(valid)

    print(new_intervals)
    intervals = merge_intervals(new_intervals)
    print(intervals)
    print(f"{154-i}: {len(intervals)} intervals {(time.time_ns() - start_time)/1_000/len(new_intervals)} µs")


print(sum([interval[1] - interval[0] + 1 for interval in intervals]))
