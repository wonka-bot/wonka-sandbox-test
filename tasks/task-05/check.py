"""Check a dining-philosophers event log against the rules.

Usage: python3 check.py <input> <actual>. Exits 0 when the log is accepted,
otherwise prints the reason and exits 1.
"""

import sys


def fail(reason: str) -> None:
    print(reason)
    sys.exit(1)


def main() -> None:
    with open(sys.argv[1]) as f:
        n, meals, eat_ms = (int(v) for v in f.read().split())

    with open(sys.argv[2]) as f:
        text = f.read()
    if text and not text.endswith("\n"):
        fail("output must end with a newline")
    lines = text.split("\n")[:-1]

    eating = [False] * (n + 1)
    eaten = [0] * (n + 1)
    now_eating = 0
    most_at_once = 0
    for line_no, line in enumerate(lines, start=1):
        parts = line.split(" ")
        if len(parts) != 2 or parts[0] not in ("START", "END") or not parts[1].isdigit():
            fail(f"line {line_no}: expected `START <id>` or `END <id>`, got {line!r}")
        i = int(parts[1])
        if not 1 <= i <= n:
            fail(f"line {line_no}: philosopher {i} does not exist")
        left = n if i == 1 else i - 1
        right = 1 if i == n else i + 1
        if parts[0] == "START":
            if eating[i]:
                fail(f"line {line_no}: philosopher {i} starts while already eating")
            for other in (left, right):
                if eating[other]:
                    fail(f"line {line_no}: philosopher {i} starts while neighbour {other} is eating")
            if eaten[i] == meals:
                fail(f"line {line_no}: philosopher {i} starts meal {meals + 1} of {meals}")
            eating[i] = True
            now_eating += 1
            most_at_once = max(most_at_once, now_eating)
        else:
            if not eating[i]:
                fail(f"line {line_no}: philosopher {i} ends a meal it did not start")
            eating[i] = False
            eaten[i] += 1
            now_eating -= 1

    for i in range(1, n + 1):
        if eating[i]:
            fail(f"philosopher {i} never ends its last meal")
        if eaten[i] != meals:
            fail(f"philosopher {i} ate {eaten[i]} meals, expected {meals}")
    if n >= 4 and eat_ms > 0 and most_at_once < 2:
        fail("no two philosophers ever ate at the same time")


if __name__ == "__main__":
    main()
