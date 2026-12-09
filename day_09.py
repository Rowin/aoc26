import typing
import enum

class TraceEnum(enum.StrEnum):
    UP_DOWN = "|"
    LEFT_RIGHT = "-"
    DOWN_RIGHT = "F"
    DOWN_LEFT = "7"
    UP_RIGHT = "L"
    UP_LEFT = "J"

obstructions: set[tuple[int, int]] = set()
damaged_traces: set[tuple[int, int]] = set()
traces: dict[tuple[int, int], TraceEnum] = dict()

with open("input_09.txt", "r") as f:
    for row, line in enumerate(f.readlines()):
        for column, node in enumerate(line):
            coordinates = (row, column)
            if node == "#":
                obstructions.add(coordinates)
            elif node == ".":
                damaged_traces.add(coordinates)
            else:
                traces[coordinates] = typing.cast(TraceEnum, node)


def get_neighbor_coord(coordinates: tuple[int, int]):
    x, y = coordinates
    return ((x, y-1), (x, y+1), (x-1, y), (x+1, y))

changes = 1
traces_to_print: list[tuple[int, int]] = list()
while changes != 0:
    changes = 0
    for position in damaged_traces.copy():
        available_neighbors: list[tuple[int, int]] = list()
        row, column = position

        neighbor = (row, column+1)
        valid_traces: set[TraceEnum] = set()
        if neighbor in damaged_traces or (neighbor in traces and (traces[neighbor] in (TraceEnum.DOWN_LEFT, TraceEnum.UP_LEFT, TraceEnum.LEFT_RIGHT))):
            valid_traces.intersection(TraceEnum.DOWN_RIGHT, TraceEnum.LEFT_RIGHT, TraceEnum.UP_RIGHT)
            available_neighbors.append(neighbor)

        neighbor = (row, column-1)
        if neighbor in damaged_traces or (neighbor in traces and (traces[neighbor] in (TraceEnum.DOWN_RIGHT, TraceEnum.UP_RIGHT, TraceEnum.LEFT_RIGHT))):
            # "LEFT"
            valid_traces.intersection(TraceEnum.LEFT_RIGHT, TraceEnum.DOWN_LEFT, TraceEnum.UP_LEFT)
            available_neighbors.append(neighbor)

        neighbor = (row+1, column)
        if neighbor in damaged_traces or (neighbor in traces and (traces[neighbor] in (TraceEnum.UP_LEFT, TraceEnum.UP_RIGHT, TraceEnum.UP_DOWN))):
            # "DOWN"
            valid_traces.intersection(TraceEnum.DOWN_LEFT, TraceEnum.DOWN_RIGHT, TraceEnum.UP_DOWN)
            available_neighbors.append(neighbor)

        neighbor = (row-1, column)
        if neighbor in damaged_traces or (neighbor in traces and (traces[neighbor] in (TraceEnum.DOWN_LEFT, TraceEnum.DOWN_RIGHT, TraceEnum.UP_DOWN))):
            # "UP"
            valid_traces.intersection(TraceEnum.UP_DOWN, TraceEnum.UP_LEFT, TraceEnum.UP_RIGHT)
            available_neighbors.append(neighbor)

        if len(available_neighbors) == 2:
            changes += 1
            damaged_traces.remove(position)
            print(position, valid_traces)
            traces[position] = list(valid_traces)[0]
            traces_to_print.append(position)

print(set(traces_to_print))
print(len(traces_to_print))
