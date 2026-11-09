# feat(task-04): run the Game of Life with NumPy

## Problem

The repository has no solution for task-04, Conway's Game of Life.

## Proposed change

Add a Python program that reads a grid from stdin, advances it G generations of Conway's Game of Life using NumPy array operations, and prints the final grid.

Optionally, the program can also write an HTML page that plays the generations as an animation.

### Rules

Each cell has 8 neighbours. In each generation, all cells update at once:

- A live cell with 2 or 3 live neighbours stays alive. Any other live cell dies.
- A dead cell with exactly 3 live neighbours becomes alive.
- Cells outside the grid are always dead. The grid does not wrap around.

### Input

The first line is `R C G`. It is followed by R lines of C characters, where `#` is a live cell and `.` is a dead one.

- 1 <= R, C <= 1000
- 0 <= G <= 1000

### Output

The grid after G generations, in the same format as the input rows: R lines of C characters, each followed by a newline.

### Optional: animation

If implemented, `python3 main.py --html <path>` prints the same output and also writes a self-contained HTML page to `<path>`. The page:

- draws the grid on a canvas, from generation 0 to generation G;
- has play and pause buttons, a speed control and a counter showing the generation number;
- works offline, with no external scripts or styles;
- stays under 20 MB. To stay under it, the page may record only every k-th generation, but it always includes generation 0 and generation G.

Without `--html`, the program writes no files.

### Example

Input:

```text
5 5 1
.....
.....
.###.
.....
.....
```

Output:

```text
.....
..#..
..#..
..#..
.....
```

## Acceptance criteria

- [ ] The program is `solutions/python/sol-task-04/main.py` and depends only on the standard library and `numpy`.
- [ ] Each generation is computed with whole-array NumPy operations, such as summing shifted copies of the grid, with no Python loop over cells.
- [ ] For each `NNN.in.txt` in `tasks/task-04/tests/`, running the program from an empty folder prints exactly the matching `NNN.out.txt`.
- [ ] A 1000 x 1000 grid with G = 1000 finishes within 10 seconds.

## Out of scope

- SciPy, PyTorch or other libraries besides NumPy.
- Wrap-around edges or rules other than standard Life (B3/S23).
- Handling malformed input.
- Changing anything outside the solution folder.

## Notes

- A larger set of test files that is not in this repository will also score the solution.
- `make test-python` checks every Python solution.
- The tests only check the text output. The HTML page is optional and not scored.
