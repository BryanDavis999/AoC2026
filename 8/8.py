SEED = "bdmwrvhq"
START = 1514
LENGTH = 16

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

def part1():
    return password(SEED, START, LENGTH)

def part2():
    return password(SEED, START + 100_000_000_000_000, LENGTH)

assert password("abcde", 60, 8) == "dceacbed"
assert password("abcde", 100_000_000_000_060, 8) == "edebcaac"

print(part1())
print(part2())
