from collections import Counter
import functools

PATTERN: dict[str, int] = {s: i for i, s in enumerate("roygbv")}

@functools.lru_cache
def get_distance(current_position: int, target: str) -> tuple[int, int]:
    next_position = PATTERN[target]
    distance = (next_position - current_position) % 6

    return distance if distance != 0 else 6, next_position

def compute_total_distance(program: str) -> int:
    current_position = 0
    total = 0
    for instruction in program:
        distance, current_position = get_distance(current_position, instruction)
        total += distance

    return total

assert compute_total_distance("obbvb") == 16
assert compute_total_distance("roygbv") == 11
assert compute_total_distance("vbgyor") == 30
assert compute_total_distance("vvvvvv") == 35

def rearrange_program(program: str) -> int:
    instructions_count = Counter(program)

    current_position = 0
    total = 0
    for _ in range(len(program)):
        selected_instruction, distance, current_position = max([(instruction, *get_distance(current_position, instruction)) for instruction in instructions_count.keys()], key=lambda x: x[1])
        total += distance

        if instructions_count[selected_instruction] == 1:
            del instructions_count[selected_instruction]
        else:
            instructions_count[selected_instruction] -= 1

    return total

assert rearrange_program("rybryb") == 32
assert rearrange_program("vrvbvg") == 33
assert rearrange_program("groovyyoyo") == 55
assert rearrange_program("roygbvroygbvroygbv") == 103

if __name__ == "__main__":
    with open("input_02.txt", "r") as f:
        program = f.readline()
        print(f"Distance with initial program: {compute_total_distance(program)}")
        print(f"Max distance with rearranged program: {rearrange_program(program)}")
