from collections import deque


def get_shortest_distance(
    robot: complex, paths: set[complex], shelters: set[complex]
) -> int:
    queue: deque[tuple[complex, complex]] = deque(
        [(robot + i, robot) for i in (1, -1, 1j, -1j)]
    )
    seen: dict[complex, int] = dict([(robot, 0)])

    while queue:
        target, parent = queue.popleft()
        if target in seen:
            continue

        seen[target] = seen[parent] + 1

        if target in shelters:
            return seen[target]

        if target in paths:
            for i in (1, -1, 1j, -1j):
                queue.append((target + i, target))


with open("input_10.txt", "r") as f:
    robots: set[complex] = set()
    paths: set[complex] = set()
    shelters: set[complex] = set()
    counts = 1
    for i, line in enumerate(f.readlines()):
        if line.strip() == "":
            counts *= sum(
                [get_shortest_distance(robot, paths, shelters) for robot in robots]
            )

            robots, paths, shelters = set(), set(), set()
            continue

        for j, position in enumerate(line.strip()):
            coordinates = complex(i, j)
            if position == "@":
                robots.add(coordinates)
            elif position == ".":
                paths.add(coordinates)
            elif position == "S":
                shelters.add(coordinates)

    counts *= sum([get_shortest_distance(robot, paths, shelters) for robot in robots])

    print(counts)
