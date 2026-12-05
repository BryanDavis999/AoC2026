from pathlib import Path

data = Path("input.txt").read_text()

def parse_buttons(data):
    buttons = []

    for token in data.split():
        token = token.strip("[]")
        if token == "oct" or token == "bksp":
            buttons.append((token,))
        elif "->" in token:
            source, target = token.split("->")
            buttons.append(("replace", int(source), int(target)))
        elif token.startswith("*"):
            buttons.append(("multiply", int(token[1:])))
        elif token.startswith("/"):
            buttons.append(("divide", int(token[1:])))
        else:
            buttons.append(("append", int(token)))

    return buttons


def press(value, button):
    operation = button[0]

    if operation == "append":
        digits = str(value) + str(button[1]) if value else str(button[1])
        return int(digits)
    if operation == "multiply":
        return value * button[1]
    if operation == "divide":
        return value // button[1]
    if operation == "replace":
        return int(str(value).replace(str(button[1]), str(button[2])))
    if operation == "oct":
        return int(oct(value)[2:])
    if operation == "bksp":
        return value // 10

def part1(data):
    buttons = parse_buttons(data)
    reachable = {0}
    frontier = {0}

    for _ in range(3):
        next_frontier = {press(value, button) for value in frontier for button in buttons}
        reachable.update(next_frontier)
        frontier = next_frontier

    return sum(reachable)

def part2(data):
    buttons = parse_buttons(data)
    reachable = {0}
    frontier = {0}

    while frontier:
        value = frontier.pop()
        for button in buttons:
            new_value = press(value, button)
            if new_value > 9999:
                new_value = value
            if new_value not in reachable:
                reachable.add(new_value)
                frontier.add(new_value)

    return sum(reachable)


example_buttons = "[9] [*9] [/2] [1->9] [oct] [bksp]"
example_reachable = { 0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999 }
assert part1(example_buttons) == 4268
assert part2(example_buttons) == 35332647

print(part1(data))
print(part2(data))
