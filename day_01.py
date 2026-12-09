from math import prod

counter: dict[int, int] = dict()
with open("input_26.txt", "r") as f:
    for line in f.readlines():
        counter[int(line)] = counter.get(int(line), 0) + 1

    sorted_count = sorted(counter.items(), key=lambda x: x[1])
    print(f"most common: {prod([i for i, _ in sorted_count[-3:]])}")
    print(f"least common: {prod([i for i, _ in sorted_count[:3]])}")