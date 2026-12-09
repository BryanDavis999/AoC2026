# OG brute force approach for part 1
from pathlib import Path

data = Path("input.txt").read_text().strip()

def password(seed, start, length):
    text = seed
    step = 1
    needed = start - 1 + length
    while len(text) < needed:
        copied = text[step - 1:step - 1 + step]
        text += copied[::-1]
        step += 1
    return text[start - 1:start - 1 + length]

def parse_input(data):
    lines = data.splitlines()
    seed = lines[0].split(": ", 1)[1]
    start = int(lines[1].split(": ", 1)[1])
    length = int(lines[2].split(": ", 1)[1])
    return seed, start, length

def part1(data):
    seed, start, length = parse_input(data)
    return password(seed, start, length)

assert password("abcde", 60, 8) == "dceacbed"

print(part1(data))
