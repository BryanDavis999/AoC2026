from pathlib import Path

data = Path("input.txt").read_text().strip()

def parse_program(data):
    program = []
    for line in data.splitlines():
        if not line.strip():
            continue

        instruction, *condition = line.split(" if ")
        expression = instruction.split(" = ", 1)[1]
        if expression.startswith("acc + "):
            operation, value = "+", int(expression.removeprefix("acc + "))
        else:
            operation, value = "-", int(expression.removesuffix(" - acc"))
        if condition:
            _, operator, threshold = condition[0].split() # [0] cause of the *
            condition = (operator, int(threshold))
        else:
            condition = None
        program.append((operation, value, condition))
    return program

def part1(data):
    accumulator = 2026
    for operation, value, condition in parse_program(data):
        if condition:
            cond_op, threshold = condition
            if not (accumulator < threshold if cond_op == "<" else accumulator > threshold):
                continue
        accumulator = accumulator + value if operation == "+" else value - accumulator

    return accumulator

def merge_intervals(intervals):
    merged = []
    for low, high in sorted(intervals): #sort by lower bound
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = merged[-1][0], max(merged[-1][1], high) #(lowest low by sort, highest high by max)
        else:
            merged.append((low, high))
    return merged

def handle_condition(condition):
    # "blah blah if acc < 10" -> skip range : (10, inf) & apply_range : (-inf, 9)
    if condition:
        operator, threshold = condition
        apply_range = (float("-inf"), threshold - 1) if operator == "<" else (threshold + 1, float("inf"))
        skip_range = (threshold, float("inf")) if operator == "<" else (float("-inf"), threshold)
    else:
        apply_range = (float("-inf"), float("inf"))
        skip_range = None
    return apply_range, skip_range

def part2(data):
    intervals = [(2026, 2026)] #singleton set {2026}
    for operation, value, condition in reversed(parse_program(data)):
        previous = []
        apply_range, skip_range = handle_condition(condition)
        # a single conditional doubles the set at worst case (acc = acc + len(set) if acc < max(set) + 1)

        def add_intersect(a,b,c,d, previous=previous):
            # A=[a,b]; B=[c,d]; A^B = [max(a,c), min(b,d)]
            left, right = max(a, c), min(b, d)
            if left <= right: previous.append((left, right))

        for low, high in intervals:
            if skip_range: add_intersect(low, high, skip_range[0], skip_range[1]) # intersect pre-op with skip range
            if operation == "+": left, right = low - value, high - value
            else: left, right = value - high, value - low
            add_intersect(left, right, apply_range[0], apply_range[1]) #intersect post-op with apply range

        intervals = merge_intervals(previous)
    return sum(high - low + 1 for low, high in intervals)

example = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""

assert part1(example) == 3545
assert part2(example) == 40

print(part1(data))
print(part2(data))
