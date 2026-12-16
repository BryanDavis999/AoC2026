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

def mundane_costs(rooms): #4 BFS runs for every mundane room, 1 for each source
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
    return costs #4x4 matrix

def compose_room(template, old_traversal_costs): #multi source dijkstra
    size = len(template)
    new_traversal_costs = {}
    for source_side in SIDES:
        distance, queue = {}, []

        def dijkstra_step(x, y, side, accumulated_cost, transition_cost, distance=distance, queue=queue):
            state = (x, y, side)
            potential_cost = accumulated_cost + transition_cost
            if potential_cost < distance.get(state, inf):
                distance[state] = potential_cost
                heappush(queue, (potential_cost, state))

        def check_on_boundary_wall(side, x, y, size=size):
            return (
                (side == "N" and y == 0) or (side == "S" and y == size - 1) or
                (side == "W" and x == 0) or (side == "E" and x == size - 1)
            )

        #initialize sides from the outer edges
        for y, row in enumerate(template):
            for x, _ in enumerate(row):
                if (check_on_boundary_wall(source_side, x, y)):
                    dijkstra_step(x, y, source_side, 0, 0)

        while queue: #dijkstras
            current_distance, (x, y, entry_side) = heappop(queue)
            if distance[x, y, entry_side] != current_distance: continue #skip stale entries

            # Walk through this child room to any of its other sides.
            for exit_side in SIDES:
                transition_cost = old_traversal_costs[template[y][x]][entry_side, exit_side]
                dijkstra_step(x, y, exit_side, current_distance, transition_cost)

            # Cross the doorway into the neighboring child room.
            dx, dy = MOVE[entry_side]
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size: #make sure we're still in the room
                dijkstra_step(nx, ny, OPPOSITE[entry_side], current_distance, 1) #crossing shared doorway costs 1

        for target_side in SIDES:
            candidates = [
                value for (x, y, side), value in distance.items()
                if side == target_side and check_on_boundary_wall(target_side, x, y)
            ]
            new_traversal_costs[source_side, target_side] = min(candidates, default=inf)
    return new_traversal_costs

def expand_costs(rooms, costs):
    return {name: compose_room(room["recursive"], costs) for name, room in rooms.items()}

def workshop_distance(data, recursive_expansions):
    rooms = parse_rooms(data)
    costs = mundane_costs(rooms)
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
