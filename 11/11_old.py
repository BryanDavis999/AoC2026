
def run_program(data, accumulator=2026):
    for line in data.splitlines():
        if not line.strip():
            continue

        instruction, *condition = line.split(" if ")
        if condition:
            register, operator, threshold = condition[0].split()
            if (operator == "<" and not accumulator < int(threshold)) or (
                operator == ">" and not accumulator > int(threshold)
            ):
                continue

        expression = instruction.split(" = ", 1)[1]
        if expression.startswith("acc + "):
            accumulator += int(expression.removeprefix("acc + "))
        else:
            constant, _ = expression.split(" - acc")
            accumulator = int(constant) - accumulator

    return accumulator


def part1(data):
    return run_program(data, 2026)
