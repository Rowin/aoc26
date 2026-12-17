import copy
import dataclasses
import enum
import re
from typing import Literal, cast


class Instruction:
    PATTERN = re.compile(r"acc = (?P<left>acc|-?\d+) (?P<sign>[+-]) (?P<right>acc|-?\d+)(?P<condition> if acc (?P<op>[<>]) (?P<limit>-?\d+))?")

    def __init__(self, instruction: str):
        m = cast(re.Match[str], re.match(self.PATTERN, instruction))

        if m.group('sign') == "+":
            fact = int(m.group('right'))
            def revert(interval: Interval):
                return interval - fact
        else:
            fact = int(m.group('left'))
            def revert(interval: Interval):
                return -(interval - fact)

        self.revert = revert

        self.has_condition = False
        if m.group("condition"):
            self.has_condition = True
            self.limit = int(m.group("limit"))
            self.op = cast(Literal["<", ">"], m.group("op"))
            if self.op == "<":
                def condition(interval: Interval):
                    return interval < self.limit
            else:
                def condition(interval: Interval):
                    return interval > self.limit

            self.condition = condition


@dataclasses.dataclass
class Interval:
    left: int
    right: int

    def __contains__(self, other: int):
        return self.left <= other <= self.right

    def __sub__(self, other: int):
        return Interval(self.left - other, self.right - other)

    def __neg__(self):
        return Interval(-self.left, -self.right)
    
    def __lt__(self, other: int):
        return self.right < other

    def __gt__(self, other: int):
        return self.left > other

    def split(self, limit: int, op: Literal["<", ">"]):
        if op == "<":
            if self.left == limit:
                return None, Interval(limit, self.right)
            return Interval(self.left, limit-1), Interval(limit, self.right)
        else:
            if self.right == limit:
                return None, Interval(self.left, limit)
            return Interval(limit+1, self.right), Interval(self.left, limit)

assert Interval(0, 10).split(5, '<') == (Interval(0, 4), Interval(5, 10))
assert Interval(0, 10).split(5, '>') == (Interval(6, 10), Interval(0, 5))


def clean_intervals(intervals: list[Interval]):
    class BoundaryType(enum.IntEnum):
        LEFT = 0
        RIGHT = 1

    boundaries_set: set[tuple[int, BoundaryType]] = set()
    for interval in intervals:
        boundaries_set.add((interval.left, BoundaryType.LEFT))
        boundaries_set.add((interval.right, BoundaryType.RIGHT))

    boundaries: list[tuple[int, BoundaryType]] = sorted(sorted(boundaries_set, key=lambda t: t[1]), key=lambda t: t[0])

    opening_count = 1
    left = boundaries[0][0]
    new_intervals: list[Interval] = []
    for boundary, _type in boundaries[1:]:
        if _type == BoundaryType.LEFT:
            if opening_count == 0:
                left = boundary
            opening_count +=1
        else:
            opening_count -= 1
            if opening_count == 0:
                new_intervals.append(Interval(left, boundary))

    return new_intervals

assert clean_intervals([Interval(0, 3), Interval(1, 4)]) == [Interval(0, 4)]
assert clean_intervals([Interval(0, 4), Interval(1, 2)]) == [Interval(0, 4)]
assert clean_intervals([Interval(0, 4), Interval(6, 9)]) == [Interval(0, 4), Interval(6, 9)]


with open("input_11.txt", "r") as f:
    instructions = [Instruction(line) for line in f]

intervals: list[Interval] = [Interval(2026, 2026)]
for i, instruction in enumerate(reversed(instructions)):
    new_intervals = []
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
                
                if instruction.limit in interval:
                    valid, invalid = interval.split(instruction.limit, instruction.op)
                    if valid:
                        new_intervals.append(instruction.revert(valid))
                    interval = invalid

                new_intervals.append(copy.copy(interval))
                interval = instruction.revert(interval)
                if instruction.condition(interval):
                    new_intervals.append(interval)
                elif instruction.limit in interval:
                    valid, _  = interval.split(instruction.limit, instruction.op)
                    if valid:
                        new_intervals.append(valid)

    intervals = clean_intervals(new_intervals)
    print(f"{i} {len(intervals)}")

print(intervals)