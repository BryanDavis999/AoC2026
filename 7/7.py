from fractions import Fraction
from pathlib import Path

data = Path("input.txt").read_text().strip()

def parse_equations(data):
    equations = []
    names = set()

    for line in data.splitlines():
        if not line.strip(): continue #fix zed adding whitespace in txt files
        name, definition = line.split(" is ", 1)
        names.add(name)

        if definition.startswith("at "):
            x, y = map(int, definition[3:].split(","))
            coefficients = {name: 1}
            result = (x, y)
            # "A is at 16,10" -> {A: 1}, (16,10)
        elif " from " in definition:
            offset, _, reference = definition.partition(" from ")
            dx, dy = map(int, offset.split(","))
            names.add(reference)
            coefficients = {name: 1, reference: -1}
            result = (dx, dy)
            # "A is -19,-27 from B? -> {A:1, B:-1}, (-19,-27)
        # elif definition.startswith("between "):
        else:
            first, _, second = definition[len("between "):].partition(" and ")
            names.update((first, second))
            coefficients = {name: 2, first: -1, second: -1}
            result = (0, 0)
            # "A is between B and C" -> {A:2, B:-1, C:-1}, (0,0)

        equations.append((coefficients, result))

    return sorted(names), equations

def eliminate_pivot(row, pivot, pivots):
    scale = row[pivot]
    basis_row, basis_x, basis_y = pivots[pivot]
    for column, value in basis_row.items():
        updated = row.get(column, Fraction(0)) - scale * value
        if updated: row[column] = updated
        else: row.pop(column)
    return scale * basis_x, scale * basis_y

def get_all_pivots(equations, indexes):
    pivots = {}
    for coefficients, result in equations:
        # {A:2, B:-1, C:-1} -> {0:Fraction(2), 1:Fraction(-1), 2:Fraction(-1)}
        row = {indexes[name]: Fraction(value) for name, value in coefficients.items()}
        rhs_x, rhs_y = map(Fraction, result)
        while row:
            pivot = min(row)
            if pivot not in pivots:
                # add new pivot, div all by pivot coeff
                scale = row[pivot]
                normalized = {column: value / scale for column, value in row.items()}
                pivots[pivot] = (normalized, rhs_x / scale, rhs_y / scale)
            else:
                #elimination
                scaled_x, scaled_y = eliminate_pivot(row, pivot, pivots)
                rhs_x -= scaled_x
                rhs_y -= scaled_y

    return pivots

def reduce_target_row(row, pivots):
    x = y = Fraction(0)
    for pivot in sorted(pivots):
        if pivot not in row: continue
        scaled_x, scaled_y = eliminate_pivot(row, pivot, pivots)
        x += scaled_x
        y += scaled_y
    return x,y

def find_location(data, target):
    names, equations = parse_equations(data)
    indexes = {name: i for i, name in enumerate(names)}
    pivots = get_all_pivots(equations, indexes)
    row = {indexes[target]: Fraction(1)}
    return reduce_target_row(row, pivots)

def part1(data):
    return find_location(data, "SHOVEL")

def part2(data):
    return find_location(data, "X")

example = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
assert part1(example) == (10185, 13797)

x, y = part1(data)
print(f"{x},{y}")

x, y = part2(data)
print(f"{x},{y}")
