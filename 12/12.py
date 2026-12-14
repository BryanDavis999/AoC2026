from collections import deque
from heapq import heappop, heappush
from math import inf
from pathlib import Path

SIDES = ("N", "E", "S", "W")
MOVE = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
OPPOSITE = {"N": "S", "E": "W", "S": "N", "W": "E"}

data = Path("input.txt").read_text().strip()

def parse_rooms(data):
    blocks, block = [], []
    for line in data.splitlines():
        if line.strip():
            block.append(line.strip())
        elif block:
            blocks.append(block)
            block = []
    if block:
        blocks.append(block)

    rooms = {}
    for header, recursive, mundane in zip(blocks[::3], blocks[1::3], blocks[2::3]):
        rooms[header[0].split('"')[1]] = {"recursive": recursive, "mundane": mundane}
    return rooms

def mundane_costs(rooms): #BFS for every mundane room source door to target door
    def get_doors(grid):
        height, width = len(grid), len(grid[0])
        return {
            "N": next((x, 0) for x in range(width) if grid[0][x] == "."),
            "E": next((width - 1, y) for y in range(height) if grid[y][-1] == "."),
            "S": next((x, height - 1) for x in range(width) if grid[-1][x] == "."),
            "W": next((0, y) for y in range(height) if grid[y][0] == "."),
        }

    costs = {}
    for name, room in rooms.items():
        grid = room["mundane"]
        doors = get_doors(grid).items()
        costs[name] = {}
        for source_side, source in doors:
            distance = {source: 0}
            queue = deque([source])
            while queue:
                x, y = queue.popleft()
                for dx, dy in MOVE.values():
                    neighbor = (x + dx, y + dy)
                    nx, ny = neighbor
                    point_on_grid = 0 <= nx < len(grid[0]) and 0 <= ny < len(grid)
                    if (point_on_grid and grid[ny][nx] == "." and neighbor not in distance):
                        distance[neighbor] = distance[x, y] + 1
                        queue.append(neighbor)
            for target_side, target in doors:
                costs[name][source_side, target_side] = distance.get(target, inf)
    return costs

def compose_room(template, costs):
    size = len(template)
    result = {} # 4x4 matrix of movement costs
    for source_side in SIDES:
        #initialize from outer edges
        distance, queue = {}, []
        def dijkstra_step(x, y, side, steps, cost, distance=distance, queue=queue):
            state = (x, y, side)
            if steps + cost < distance.get(state, inf):
                distance[state] = steps + cost
                heappush(queue, (steps + cost, state))

        def check_on_boundary(side, x, y, size=size):
            return (
                (side == "N" and y == 0) or (side == "S" and y == size - 1) or
                (side == "W" and x == 0) or (side == "E" and x == size - 1)
            )
        #initialize sides
        for y, row in enumerate(template):
            for x, _ in enumerate(row):
                if (check_on_boundary(source_side, x, y)):
                    dijkstra_step(x, y, source_side, 0, 0)

        while queue: #dijkstras
            steps, (x, y, entry_side) = heappop(queue)
            if distance[x, y, entry_side] != steps: #skip stale entries
                continue

            # Walk through this child room to any of its other sides.
            for exit_side in SIDES:
                cost = costs[template[y][x]][entry_side, exit_side]
                dijkstra_step(x, y, exit_side, steps, cost)

            # Cross the doorway into the neighboring child room.
            dx, dy = MOVE[entry_side]
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size:
                dijkstra_step(nx, ny, OPPOSITE[entry_side], steps, 1)

        for target_side in SIDES:
            candidates = [
                value for (x, y, side), value in distance.items()
                if side == target_side and check_on_boundary(target_side, x, y)
            ]
            result[source_side, target_side] = min(candidates, default=inf)
    return result


def expand_costs(rooms, costs):
    return {name: compose_room(room["recursive"], costs) for name, room in rooms.items()}


def workshop_distance(data, recursive_expansions):
    rooms = parse_rooms(data)
    costs = mundane_costs(rooms)
    # The initial T grid is one composition, followed by the requested expansions.
    for _ in range(recursive_expansions + 1):
        costs = expand_costs(rooms, costs)
    return costs["T"]["W", "E"]


def part1(data):
    return workshop_distance(data, 8)


example = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##

Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##

Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##

Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""

assert workshop_distance(example, 0) == 40
assert part1(example) == 19472200

print(part1(data))
