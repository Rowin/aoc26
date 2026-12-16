import typing
import enum


class TraceEnum(enum.StrEnum):
    UP_DOWN = "|"
    LEFT_RIGHT = "-"
    DOWN_RIGHT = "F"
    DOWN_LEFT = "7"
    UP_RIGHT = "L"
    UP_LEFT = "J"


class NeighborEnum(enum.IntFlag):
    UP = enum.auto()
    DOWN = enum.auto()
    LEFT = enum.auto()
    RIGHT = enum.auto()


trace_price: dict[TraceEnum, int] = {
    TraceEnum.UP_DOWN: 2,
    TraceEnum.LEFT_RIGHT: 3,
    TraceEnum.DOWN_RIGHT: 5,
    TraceEnum.DOWN_LEFT: 7,
    TraceEnum.UP_RIGHT: 11,
    TraceEnum.UP_LEFT: 13,
}


def position_factor(position: complex) -> int:
    return int(1 + position.real + 1_000 * position.imag)


obstructions: set[complex] = set()
damaged_traces: set[complex] = set()
traces: dict[complex, TraceEnum] = dict()

with open("input_09.txt", "r") as f:
    for row, line in enumerate(f.readlines()):
        for column, node in enumerate(line.strip()):
            coordinates = complex(row, column)
            if node == "#":
                obstructions.add(coordinates)
            elif node == ".":
                damaged_traces.add(coordinates)
            else:
                traces[coordinates] = typing.cast(TraceEnum, node)

map_traces: dict[NeighborEnum, TraceEnum] = {
    NeighborEnum.UP | NeighborEnum.DOWN: TraceEnum.UP_DOWN,
    NeighborEnum.UP | NeighborEnum.LEFT: TraceEnum.UP_LEFT,
    NeighborEnum.UP | NeighborEnum.RIGHT: TraceEnum.UP_RIGHT,
    NeighborEnum.DOWN | NeighborEnum.LEFT: TraceEnum.DOWN_LEFT,
    NeighborEnum.DOWN | NeighborEnum.RIGHT: TraceEnum.DOWN_RIGHT,
    NeighborEnum.LEFT | NeighborEnum.RIGHT: TraceEnum.LEFT_RIGHT,
}

done_changes: bool = True
while done_changes:
    done_changes = False
    for position in damaged_traces.copy():
        forced_neighbors: NeighborEnum = 0

        neighbor = position + 1j
        if neighbor in traces and (
            traces[neighbor]
            in (TraceEnum.DOWN_LEFT, TraceEnum.UP_LEFT, TraceEnum.LEFT_RIGHT)
        ):
            # "RIGHT"
            forced_neighbors |= NeighborEnum.RIGHT

        neighbor = position - 1j
        if neighbor in traces and (
            traces[neighbor]
            in (TraceEnum.DOWN_RIGHT, TraceEnum.UP_RIGHT, TraceEnum.LEFT_RIGHT)
        ):
            # "LEFT"
            forced_neighbors |= NeighborEnum.LEFT

        neighbor = position + 1
        if neighbor in traces and (
            traces[neighbor]
            in (TraceEnum.UP_LEFT, TraceEnum.UP_RIGHT, TraceEnum.UP_DOWN)
        ):
            # "DOWN"
            forced_neighbors |= NeighborEnum.DOWN

        neighbor = position - 1
        if neighbor in traces and (
            traces[neighbor]
            in (TraceEnum.DOWN_LEFT, TraceEnum.DOWN_RIGHT, TraceEnum.UP_DOWN)
        ):
            # "UP"
            forced_neighbors |= NeighborEnum.UP

        if forced_neighbors in map_traces:
            done_changes = True
            damaged_traces.remove(position)
            traces[position] = map_traces[forced_neighbors]
            continue

        valid_neighbors = forced_neighbors
        neighbor = position + 1j
        if neighbor in damaged_traces:
            # "RIGHT"
            valid_neighbors |= NeighborEnum.RIGHT

        neighbor = position - 1j
        if neighbor in damaged_traces:
            # "LEFT"
            valid_neighbors |= NeighborEnum.LEFT

        neighbor = position + 1
        if neighbor in damaged_traces:
            # "DOWN"
            valid_neighbors |= NeighborEnum.DOWN

        neighbor = position - 1
        if neighbor in damaged_traces:
            # "UP"
            valid_neighbors |= NeighborEnum.UP

        if valid_neighbors in map_traces:
            done_changes = True
            damaged_traces.remove(position)
            traces[position] = map_traces[valid_neighbors]

print(
    sum(
        [
            position_factor(position) * trace_price[trace]
            for position, trace in traces.items()
        ]
    )
)

N = int((len(damaged_traces) + len(traces) + len(obstructions)) ** 0.5)
with open("output.txt", "w") as f:
    for row in range(N):
        line = ""
        for column in range(N):
            if complex(row, column) in obstructions:
                line += "#"
            elif complex(row, column) in traces:
                line += traces[complex(row, column)]
            else:
                line += "."
        f.write(line + "\n")
