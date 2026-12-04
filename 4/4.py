from pathlib import Path

data = Path("input.txt").read_text().splitlines()

def minimum_instructions(barcode):
    for sequence_length in range(1, len(barcode) + 1):
        colors_at_position = {}
        coherent = True

        for i, color in enumerate(barcode):
            if color == "?":
                continue
            position = i % sequence_length
            if (position in colors_at_position and colors_at_position[position] != color):
                coherent = False
                break
            colors_at_position[position] = color

        if coherent:
            return sequence_length

    return 0


def part1(barcodes):
    return sum(minimum_instructions(barcode) for barcode in barcodes)

def part2(lines):
    barcode = "".join(line.strip() for line in lines)
    return minimum_instructions(barcode)

example = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]

assert minimum_instructions(example[0]) == 3
assert minimum_instructions(example[1]) == 2
assert minimum_instructions(example[2]) == 5
assert minimum_instructions(example[3]) == 4
assert minimum_instructions(example[4]) == 1
assert minimum_instructions(example[5]) == 1
assert part1(example) == 16

print(part1(data))
print(part2(data))
