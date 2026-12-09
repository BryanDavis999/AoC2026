from pathlib import Path

data = Path("input.txt").read_text().strip()

def get_step_length(step): # Forward pass of triangular number sequence
    return ((step - 1) * step // 2)

def get_step_number(distance): # Invert (n*(n+1)/2)
    return (int((8 * distance + 1)**0.5 - 1)) // 2 + 1

def letter_at(seed, index):
    while index >= len(seed):
        index_from_seed = index - len(seed)
        step = get_step_number(index_from_seed)
        previous_block_length = len(seed) + get_step_length(step)

        block_offset = index - previous_block_length
        final_index_of_original_slice = 2 * step - 2 #og goes from (step - 1) to (2 * step - 2)
        index = final_index_of_original_slice - block_offset
    return seed[index]

def password(seed, start, length):
    return "".join(letter_at(seed, start + offset - 1) for offset in range(length))

def parse_input(data):
    lines = data.splitlines()
    seed = lines[0].split(": ", 1)[1]
    start = int(lines[1].split(": ", 1)[1])
    length = int(lines[2].split(": ", 1)[1])
    return seed, start, length

def part1(data):
    seed, start, length = parse_input(data)
    return password(seed, start, length)

def part2(data):
    seed, start, length = parse_input(data)
    return password(seed, start + 100_000_000_000_000, length)

assert password("abcde", 60, 8) == "dceacbed"
assert password("abcde", 100_000_000_000_060, 8) == "edebcaac"

print(part1(data))
print(part2(data))
