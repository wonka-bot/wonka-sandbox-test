# feat(task-05): simulate the dining philosophers in Go

## Problem

The repository has no solution for task-05, the dining philosophers problem.

## Proposed change

Add a Go program that runs the dining philosophers concurrently and prints a log of every meal.

N philosophers sit at a round table, numbered 1 to N. There is one fork between each pair of neighbours, so philosopher `i` shares a fork with philosopher `i - 1` and another with philosopher `i + 1`. Philosopher 1 and philosopher N are also neighbours. To eat, a philosopher must hold both of their forks, so two neighbours never eat at the same time.

Each philosopher eats M meals. A meal takes T milliseconds of real time, measured with `time.Sleep` or a timer, while the philosopher holds both forks.

Optionally, the program can also draw a timeline of the meals as an SVG file.

### Input

One line `N M T`.

- 2 <= N <= 1000
- 1 <= M <= 100
- 0 <= T <= 100
- M * T <= 1000

### Output

One line per event, in the order the events happen:

- `START <i>` once philosopher `i` holds both forks, before the meal starts.
- `END <i>` once the meal is over, before philosopher `i` puts down either fork.

Lines from different goroutines must not interleave, and every line must be printed before the program exits.

### Optional: timeline

If implemented, `main --svg <path>` prints the same log and also writes an SVG to `<path>`. The SVG:

- has one row per philosopher, labelled with its number, and time from the first `START` to the last `END` along the x axis;
- draws each meal as a bar from its `START` to its `END`, at the times the program measured;
- fits every row in its view box, including N = 1000.

Without `--svg`, the program writes no files.

### Example

Input:

```text
5 3 10
```

Output, the first lines of one accepted log:

```text
START 1
START 3
END 1
START 5
END 3
START 2
...
```

## Acceptance criteria

- [ ] The program is in `solutions/go/sol-task-05/`, with a `go.mod`, and uses only the Go standard library.
- [ ] Each philosopher runs in its own goroutine, and the forks are shared state guarded by `sync` primitives or channels.
- [ ] `go vet` passes, and the build with `-race` reports no data races.
- [ ] For each `NNN.in.txt` in `tasks/task-05/tests/`, the log from an empty folder is accepted by `python3 tasks/task-05/check.py NNN.in.txt <output>`.
- [ ] No input deadlocks, and every input finishes within 10 seconds, including N = 1000 with M * T = 1000.

## Out of scope

- Thinking time between meals, or meals of different lengths.
- Fairness beyond every philosopher finishing its M meals.
- Handling malformed input.
- Changing anything outside the solution folder.

## Notes

- `check.py` accepts a log when every philosopher eats exactly M meals, every `START` has a matching `END`, and no philosopher starts while a neighbour is eating. When N >= 4 and T > 0, at least two philosophers must eat at the same time at some point.
- More than one log is correct, so the tests have no `.out.txt` files.
- A larger set of test files that is not in this repository will also score the solution.
- `make test-go` builds every Go solution with `go vet` and `-race`, then checks it.
- The tests only check the text log. The SVG is optional and not scored.
