from pathlib import Path

from ortools.sat.python import cp_model

CONNECTION_ITEMS = (("|","NS"), ("-","EW"), ("F","SE"), ("7","SW"), ("L","NE"), ("J","NW"), ("#",""))
CONNECTIONS = {k:frozenset(v) for k,v in CONNECTION_ITEMS}
SHAPES = ('|', '-', 'F', '7', 'L', 'J')
SHAPE_FOR_CONNECTIONS = {v:k for k,v in CONNECTIONS.items() if k in SHAPES}

BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRECTIONS = ((0, -1, "N", "S"), (1, 0, "E", "W"), (0, 1, "S", "N"), (-1, 0, "W", "E"))

def tile_cost(tile, x, y):
    return BASE_TIME[tile] * (1 + y + 1000 * x)

def parse_board(data):
    return [line.strip() for line in data.splitlines() if line.strip()]

def initial_domains(board):
    return {
        (x, y): (set(SHAPES) if tile == "." else {tile})
        for y, row in enumerate(board) for x, tile in enumerate(row)
    }

def propagate_constraints(domains, width, height):
    while True:
        updated = {}
        for (x, y), domain in domains.items():
            possible = set()
            for tile in domain:
                for dx, dy, direction, opposite in DIRECTIONS:
                    nx, ny = x + dx, y + dy
                    # check if in board
                    if not (0 <= nx < width and 0 <= ny < height):
                        if direction in CONNECTIONS[tile]:
                            break
                    # check if no neighbor has the opposite connection
                    elif not any(
                        (direction in CONNECTIONS[tile]) == (opposite in CONNECTIONS[neighbor])
                        for neighbor in domains[nx, ny]
                    ):
                        break
                else:
                    # passed all 4 side checks without a break
                    possible.add(tile)
            if not possible:
                raise ValueError(f"No valid shape at {(x, y)}")
            updated[x, y] = possible
        if updated == domains:
            return domains
        domains = updated

def print_time(domains):
    return sum(
        tile_cost(shape, x, y) for (x, y), shapes in domains.items()
        if len(shapes) == 1 and (shape:=next(iter(shapes))) != "#"
    )

def part1(data):
    board = parse_board(data)
    domains = propagate_constraints(initial_domains(board), len(board[0]), len(board))
    return print_time(domains)

def build_loop_model(board):
    positions = [(x, y) for y, row in enumerate(board) for x, tile in enumerate(row) if tile != "#"]
    index = {position: i for i, position in enumerate(positions)} #OR tools circuit arcs have integer node IDs
    model = cp_model.CpModel()
    arcs = [] # (u, v, bool) for the model
    arc_vars = {} # u,v to its bool(u->v) for the conversion back later

    def is_shared_boundary_open(tile, direction, other, opposite):
        wants_here = None if tile == "." else direction in CONNECTIONS[tile]
        wants_there = None if other == "." else opposite in CONNECTIONS[other]
        return wants_here if wants_there is None else wants_there if wants_here is None else wants_here
        #assume wants_here is wants_there if both aren't none

    for x, y in positions:
        tile = board[y][x]

        for dx, dy, direction, opposite in ((1, 0, "E", "W"), (0, 1, "S", "N")): #just LR & UD
            neighbor = (x + dx, y + dy)
            if neighbor not in index: continue #skip if outside graph or #
            other = board[neighbor[1]][neighbor[0]]

            condition = is_shared_boundary_open(tile, direction, other, opposite)
            u, v = index[x, y], index[neighbor]
            forward, backward = model.new_bool_var(f"{u}_{v}"), model.new_bool_var(f"{v}_{u}")
            if condition is not None: model.add(forward + backward == int(condition))

            arcs.extend(((u, v, forward), (v, u, backward)))
            arc_vars[u, v], arc_vars[v, u] = forward, backward

    model.add_circuit(arcs)
    return model, positions, arc_vars

def solved_loop_shapes(positions, arc_vars, solver):
    directions = [set() for _ in positions] # eventually every set should have 2 directions
    direction_for_delta = {(dx, dy): direction for dx, dy, direction, _ in DIRECTIONS} # (1,0) -> E
    opposite = {direction: other for _, _, direction, other in DIRECTIONS} # E -> W

    for (u, v), variable in arc_vars.items():
        if solver.value(variable): # false implies directed arc wasn't selected
            x1, y1 = positions[u]
            x2, y2 = positions[v]
            direction = direction_for_delta[x2 - x1, y2 - y1]
            directions[u].add(direction)
            directions[v].add(opposite[direction])

    return [SHAPE_FOR_CONNECTIONS[frozenset(connected)] for connected in directions]

def part2(data):
    board = parse_board(data)
    model, positions, arc_vars = build_loop_model(board)
    solver = cp_model.CpSolver()
    if solver.solve(model) not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise ValueError("Something went wrong")

    shapes = solved_loop_shapes(positions, arc_vars, solver)
    return sum(tile_cost(shape, x, y) for shape, (x, y) in zip(shapes, positions))

small_example = "F-7\n|#|\nL-J"
example = """\
...#..
......
F...F.
L..7..
......
...#.."""
larger_example = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""

assert part1(small_example) == 50104
assert part1(example) == 290521
assert part1(larger_example) == 1853455
assert part2(small_example) == 50104
assert part2(example) == 662985
assert part2(larger_example) == 2663193

data = Path("input.txt").read_text().strip()
print(part1(data))
print(part2(data))
