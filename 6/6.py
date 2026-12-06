from pathlib import Path

data = Path("input.txt").read_text().strip()

def parse_graph(data):
    graph = {}
    for line in data.splitlines():
        light, neighbors = line.split("-", 1)
        graph.setdefault(light, set())
        for neighbor in neighbors.split(","):
            graph.setdefault(neighbor, set())
            graph[light].add(neighbor)
            graph[neighbor].add(light)
    return graph

def distances_from(graph, start):
    #Why is it always BFS lmao
    distances = {start: 0}
    queue = [start]
    while queue:
        light = queue[0]
        queue = queue[1:]
        for neighbor in graph[light]:
            if neighbor not in distances:
                distances[neighbor] = distances[light] + 1
                queue += [neighbor]
    return distances

def get_x_y_coordinates(graph):
    side = int(len(graph)**0.5) - 1
    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]

    corner_distances = {corner: distances_from(graph, corner) for corner in corners}
    a = corners[0]
    b = min(corners[1], corners[2], key=lambda corner:corner_distances[a][corner])

    coordinates = {}
    for c in graph:
        ac, bc = corner_distances[a][c], corner_distances[b][c]
        x, y = (ac - bc + side) // 2, (ac + bc - side) // 2
        coordinates[c] = (x, y)

    return coordinates

def reposition_target(graph, real_ancs, target):
    all_coords = get_x_y_coordinates(graph)
    anchors = ("1", "2", "3")
    anchor_coords = [all_coords[point] for point in anchors]

    for flip in (False, True):
        for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            def transform(point):
                x, y = point
                if flip: x, y = y, x
                return sx * x, sy * y

            trans_ancs = [transform(anchor) for anchor in anchor_coords]
            # displacement bullshit after rotation/flip
            dx, dy = real_ancs[0][0] - trans_ancs[0][0], real_ancs[0][1] - trans_ancs[0][1]
            if all(tx + dx == rx and ty + dy == ry for (tx, ty), (rx, ry) in zip(trans_ancs, real_ancs)):
                x, y = transform(all_coords[target])
                return x + dx, y + dy

def part1(data):
    graph = parse_graph(data)
    middle = (int(len(graph)**0.5) - 1) //2
    coords = get_x_y_coordinates(graph)
    return next(p for p, xy in coords.items() if xy == tuple([middle]*2))

def part2(data, anchor_coordinates=((47, 30), (29, 59), (56, 35))):
    graph = parse_graph(data)
    return reposition_target(graph, anchor_coordinates, "2026")


example = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

assert part1(example) == "6"
example_graph = parse_graph(example)
example_anchor_coords = ((11, 20), (10, 22), (12, 20))
assert reposition_target(example_graph, example_anchor_coords, "7") == (12, 22)

print(part1(data))
x, y = part2(data)
print(f"{x},{y}")
