def parse_barcode(barcode: str) -> dict[int, str]:
    return {i: c for i, c in enumerate(barcode.strip("?")) if c in "roygbv"}

def find_min_operation_count(barcode: str) -> int:
    positions = parse_barcode(barcode)

    if len(positions) <= 1:
        return 1

    for i in range(1, max(positions)+2):
        instructions: dict[int, str] = dict()
        for p, c in positions.items():
            if p % i in instructions and instructions[p%i] != c:
                break

            instructions[p%i] = c
        else:
            return i

assert find_min_operation_count("o??v???y") == 5
assert find_min_operation_count("??bg?v??") == 4
assert find_min_operation_count("??b?????") == 1
assert find_min_operation_count("???") == 1
assert find_min_operation_count("bb?") == 1

if __name__ == "__main__":
    with open("input_04.txt", "r") as f:
        lines = f.read()
        print(f"Total number of barcode instructions: {sum([find_min_operation_count(l) for l in lines.splitlines()])}")
        print(f"For one big barcode: {find_min_operation_count(''.join(lines.splitlines()))}")