# [1->9] [7] [9] [*5] [bksp] [*9] [oct] [/3] [0->4]
buttons = [("rep", 1, 9),("app", 7),("app", 9),("mul", 5),("bksp",),("mul", 9),("oct",),("div", 3),("rep", 0, 4)]

def press(value, button):
    op = button[0]
    if op == "app":
        digits = str(value) + str(button[1]) if value!=0 else str(button[1])
        return int(digits)
    if op == "mul":
        return value * button[1]
    if op == "div":
        return value // button[1]
    if op == "rep":
        return int(str(value).replace(str(button[1]), str(button[2])))
    if op == "oct":
        return int(oct(value)[2:])
    if op == "bksp":
        return value // 10

def part1(buttons):
    reachable = {0}
    frontier = {0}

    for i in range(3):
        next_frontier = {press(value, button) for value in frontier for button in buttons}
        frontier = next_frontier
        reachable.update(next_frontier)

    return sum(reachable)

def part2(buttons):
    reachable = {0}
    frontier = {0}

    while frontier:
        value = frontier.pop()
        for button in buttons:
            new_value = press(value, button)
            new_value = value if new_value > 9999 else new_value

            if new_value not in reachable:
                reachable.add(new_value)
                frontier.add(new_value)

    return sum(reachable)

# [9] [*9] [/2] [1->9] [oct] [bksp]
example_buttons = [("app", 9), ("mul", 9), ("div", 2), ("rep", 1, 9), ("oct",), ("bksp",)]
example_reachable = {0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999}
assert part1(example_buttons) == 4268
assert part2(example_buttons) == 35332647

print(part1(buttons))
print(part2(buttons))
