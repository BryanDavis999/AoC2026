from collections import Counter
from functools import reduce
from pathlib import Path

data = [int(l) for l in Path("input.txt").read_text().strip().splitlines()]

def sorted_counter(numbers, reverse):
    return sorted(Counter(numbers).items(), key=lambda item:item[1], reverse=reverse)

def product(array):
    return reduce(lambda a,b:a*b, array)

def part1(data):
    return product([number for number, _ in sorted_counter(data, True)[:3]])

def part2(data):
    return product([number for number, _ in sorted_counter(data, False)[:3]])

print(part1(data))
print(part2(data))
