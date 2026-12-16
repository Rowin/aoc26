import dataclasses
import math
import re

with open("input_11.txt", "r") as f:
    instructions = [Instruction(line) for line in f.readlines()]

@dataclasses.dataclass
class Interval:
    start: int = -math.inf
    end: int = math.inf

    def __contains__(self, item: int):
        return self.start <= item <= self.end


INSTRUCTION_PATTERN = re.compile(r"acc = (?P<left>acc|\d+) (?P<sign>[-+]) (?P<right>acc|\d+)(?P<condition> if acc (?P<op>[<>]) (?P<limit>\d+))")

class Instruction:
    def __init__(self, instruction: str):
        m = re.match(INSTRUCTION_PATTERN, instruction.strip())

        self.left, self.right, self.sign = m.groups(("left", "right", "sign"))
        
        self.has_condition = False
        if m.group("condition") is not None:
            self.has_condition = True
            self.op, self.limit = m.groups("op", "limit")


intervals = [Interval()]
for instruction in instructions:
    ...
