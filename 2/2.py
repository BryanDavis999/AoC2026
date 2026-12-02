from collections import Counter
from itertools import pairwise
from pathlib import Path

data = Path("input.txt").read_text().strip()

def get_distance(current, target):
    circle = "roygbv"
    length = len(circle)
    return ((circle.index(target) - circle.index(current)) % length) or length

def part1(sequence):
    new_sequence = "r" + sequence
    return sum(get_distance(a,b) for a,b in pairwise(new_sequence))

def part2(sequence):
    remaining = Counter(sequence)
    current = "r"
    total = 0

    while remaining:
        target = max(remaining, key=lambda color: get_distance(current, color))
        total += get_distance(current, target)
        current = target
        remaining[target] -= 1
        if remaining[target] == 0:
            del remaining[target]

    return total

assert part1("obbvb") == 16
assert part1("roygbv") == 11
assert part1("vbgyor") == 30
assert part1("vvvvvv") == 35

assert part2("rybryb") == 32
assert part2("vrvbvg") == 33
assert part2("groovyyoyo") == 55
assert part2("roygbvroygbvroygbv") == 103

print(part1(data))
print(part2(data))
