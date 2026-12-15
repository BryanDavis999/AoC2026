from heapq import heappop, heappush
from math import prod
from pathlib import Path

data = Path("input.txt").read_text().strip()
MOVES = ((0, -1), (1, 0), (0, 1), (-1, 0))

def get_regions(data):
    result, current = [], []
    for line in data.splitlines():
        if line.strip():
            current.append(line.strip())
        elif current:
            result.append(current)
            current = []
    if current:
        result.append(current)
    return result

def get_connected_areas(rows):
    tiles = {(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row) if tile != "#"}
    connected_areas = []
    while tiles:
        start = tiles.pop()
        area, queue = {start}, [start]
        for x, y in queue:
            for dx, dy in MOVES:
                neighbor = x + dx, y + dy
                if neighbor in tiles:
                    tiles.remove(neighbor)
                    area.add(neighbor)
                    queue.append(neighbor)

        #assume 1 robot and 1 shelter per connected area
        robot = next((x, y) for x, y in area if rows[y][x] == "@")
        shelter = next((x, y) for x, y in area if rows[y][x] == "S")
        connected_areas.append((area, robot, shelter))
    return connected_areas

def manhattan_BFS(rows):
    total = 0
    for area, start, goal in get_connected_areas(rows):
        distance = {start: 0}
        queue = [start]
        for x, y in queue:
            for dx, dy in MOVES:
                neighbor = x + dx, y + dy
                if neighbor in area and neighbor not in distance:
                    distance[neighbor] = distance[x, y] + 1
                    queue.append(neighbor)
        total += distance[goal]
    return total

def get_automata(rows):
    automata = []
    for area, start, goal in get_connected_areas(rows):
        #get all transitions for each bot
        reverse = {tile: set() for tile in area} #for the reverse BFS
        transitions = {}
        for x, y in area:
            next_tiles = tuple(
                (x + dx, y + dy) if (x + dx, y + dy) in area else (x, y) #if blocked, stay
                for dx, dy in MOVES
            ) # 1 move for each cardinal direction
            transitions[x, y] = next_tiles
            for tile in next_tiles: reverse[tile].add((x, y))

        #reverse BFS for each tile for the heuristic
        distances = {goal: 0}
        queue = [goal]
        for tile in queue:
            for previous in reverse[tile]:
                if previous not in distances:
                    distances[previous] = distances[tile] + 1
                    queue.append(previous)

        automata.append((start, transitions, distances))

    return automata

def automata_a_star(rows):
    automata = get_automata(rows)
    initial_positions = tuple(machine[0] for machine in automata)
    heuristic = lambda positions: max(machine[2].get(position) for machine, position in zip(automata, positions))
    frontier = [(heuristic(initial_positions), 0, initial_positions)] #smart guess, steps, positions
    best = {initial_positions: 0} #map positions to steps

    while frontier:
        _, steps, combo_pos = heappop(frontier)
        if steps != best[combo_pos]: continue #suboptimal way to reach position combo
        if heuristic(combo_pos) == 0: return steps #all machines at shelter
        for move in range(4):
            next_move = tuple(machine[1][tile][move] for machine, tile in zip(automata, combo_pos))
            if steps + 1 < best.get(next_move, float("inf")):
                estimate = heuristic(next_move)
                best[next_move] = steps + 1
                heappush(frontier, (estimate + steps + 1, steps + 1, next_move))

    raise ValueError("Something went wrong")

def part1(data):
    return prod(manhattan_BFS(region) for region in get_regions(data))

def part2(data):
    return prod(automata_a_star(region) for region in get_regions(data))

example = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

assert [manhattan_BFS(region) for region in get_regions(example)] == [28, 36, 48]
assert part1(example) == 48384
assert [automata_a_star(region) for region in get_regions(example)] == [21, 16, 34]
assert part2(example) == 11424

print(part1(data))
print(part2(data))
