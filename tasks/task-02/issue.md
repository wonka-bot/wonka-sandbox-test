# feat(task-02): solve rectangular assignment problems in C++

## Problem

The repository has no solution for task-02, minimum-cost assignment.

## Proposed change

Add a C++ program that reads a cost matrix from stdin and prints the minimum total cost of assigning the rows to the columns.

Each row and each column may be used at most once. Exactly min(R, C) cells must be chosen, so every row or every column is used, whichever there are fewer of.

### Input

The first line is `R C`, followed by R lines of C integers separated by single spaces.

- 1 <= R, C <= 1000
- -10^9 <= each cost <= 10^9

### Output

The minimum total cost as a decimal integer, followed by a newline. Print nothing else.

### Examples

| Input | Output | Case |
|---|---|---|
| `2 3` / `4 1 3` / `2 0 5` | `3` | More columns than rows |
| `3 2` / `1 2` / `3 1` / `5 5` | `2` | More rows than columns |
| `2 2` / `-1 0` / `0 -5` | `-6` | Negative costs |
| `2 2` / `1 2` / `2 100` | `4` | Choosing the cheapest cell first gives 101 |
| `3 3` / `7 7 7` / `7 7 7` / `7 7 7` | `21` | Every assignment ties |

In the table, `/` marks a line break.

## Acceptance criteria

- [ ] The program is in `solutions/cpp/sol-task-02/`, builds as C++20, and uses only the C++ standard library.
- [ ] For each `NNN.in.txt` in `tasks/task-02/tests/`, the program prints exactly the matching `NNN.out.txt`.
- [ ] A 1000 x 1000 matrix finishes within 10 seconds.
- [ ] The answer is correct when the total does not fit in 32 bits.

## Out of scope

- Printing which cells were chosen.
- Handling malformed input.
- Changing anything outside the solution folder.

## Notes

- A larger set of test files that is not in this repository will also score the solution, including large matrices and adversarial ties.
- Any algorithm that meets the time limit is acceptable.
- `make test-cpp` builds and checks every C++ solution.
