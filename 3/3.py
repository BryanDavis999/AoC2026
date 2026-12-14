from pathlib import Path

data = Path("input.txt").read_text().strip()

def get_tree_representations(grid):
    return {(x, y) for y, row in enumerate(grid) for x, pos in enumerate(row) if pos == "#"}

def part1(data):
    grid = [line.strip() for line in data.splitlines() if line.strip()]
    height, width = len(grid), len(grid[0])
    trees = get_tree_representations(grid)

    squares = 0
    for x, y in trees:
        for delta in range(1, min(width - x, height - y)):
            nx, ny = x + delta, y + delta
            if ((nx, y) in trees and (x, ny) in trees and (nx, ny) in trees):
                squares += 1

    return squares

def part2(data):
    grid = [line.strip() for line in data.splitlines() if line.strip()]
    height, width = len(grid), len(grid[0])
    trees = get_tree_representations(grid)

    def check_is_tree_on_map(x, y):
        return (0 <= x < width and 0 <= y < height and (x,y) in trees)

    squares = 0
    for x1, y1 in trees:
        for x2, y2 in trees:
            if x1==x2 and y1==y2:
                continue

            dx, dy = x2 - x1, y2 - y1
            #(dy, dx) -> (-dy, dx) when ya pivot 90deg
            x3, y3 = x1 - dy, y1 + dx
            x4, y4 = x2 - dy, y2 + dx

            if (check_is_tree_on_map(x3,y3) and check_is_tree_on_map(x4,y4)):
                squares += 1

    return squares // 4

one_square = "#...#\n.....\n.....\n.....\n#...#"
five_squares = "#.#.#\n.....\n#.#.#\n.....\n#.#.#"

all_trees_5 = "\n".join(["#####"] * 5)
all_trees_7 = "\n".join(["#######"] * 7)

rotated_square = ".#...\n....#\n.....\n#....\n...#."
diamond = "..#..\n.....\n#...#\n.....\n..#.."
larger_rotated_square = "....#..\n.......\n#......\n.......\n......#\n.......\n..#...."
six_squares = "#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#"

assert part1(one_square) == 1
assert part1(five_squares) == 5
assert part1(all_trees_5) == 30

assert part2(one_square) == 1
assert part2(rotated_square) == 1
assert part2(diamond) == 1
assert part2(larger_rotated_square) == 1
assert part2(six_squares) == 6
assert part2(all_trees_7) == 196

print(part1(data))
print(part2(data))
