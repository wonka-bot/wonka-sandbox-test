# feat(task-03): triangulate points with Delaunay in Node.js

## Problem

The repository has no solution for task-03, a Delaunay triangulation.

## Proposed change

Add a Node.js program that reads points from stdin and prints a Delaunay triangulation of them: a set of triangles whose corners are the input points, that exactly covers their convex hull, and where no point lies strictly inside the circumcircle of any triangle.

Optionally, the program can also draw the triangulation as an SVG file.

### Input

The first line is `N`, followed by N lines of `x y` integers separated by a single space. Points are numbered 1 to N in input order.

- 1 <= N <= 10000
- -10^6 <= x, y <= 10^6
- All points are distinct.

### Output

The number of triangles T, then T lines of three point numbers `a b c` separated by single spaces.

- Triangles and their corners may be printed in any order.
- Every point is a corner of at least one triangle, including points that lie on an edge of the convex hull.
- No triangle has zero area.
- When N < 3 or all points lie on one line, print `0`.
- When 4 or more points lie on one circle, more than one triangulation is correct, and any of them is accepted.

### Optional: drawing

If implemented, `node main.js --svg <path>` prints the same output and also writes an SVG to `<path>`. The SVG shows every triangle edge as a line and every point as a dot, with the y axis pointing up, scaled to fit a 1000 x 1000 view box. Without `--svg`, the program writes no files.

### Example

Input:

```text
4
0 0
4 0
0 3
5 4
```

Output, one of the accepted answers:

```text
2
1 2 3
2 4 3
```

The other diagonal, `1 4` instead of `2 3`, is rejected, because point 2 is inside the circle through points 1, 4 and 3.

## Acceptance criteria

- [ ] The program is `solutions/node/sol-task-03/main.js` and uses only Node.js built-in modules, with no npm packages.
- [ ] For each `NNN.in.txt` in `tasks/task-03/tests/`, the output from an empty folder is accepted by `python3 tasks/task-03/check.py NNN.in.txt <output>`.
- [ ] 10000 points finish within 10 seconds.
- [ ] The answer is correct when points are exactly or almost cocircular, which floating-point circle tests get wrong at these coordinates.

## Out of scope

- Changing anything outside the solution folder.
- Handling malformed input or duplicate points.
- Voronoi cells, constrained edges or point removal.

## Notes

- A larger set of test files that is not in this repository will also score the solution, including grids, points on one circle and collinear points.
- `make test-node` builds and checks every Node.js solution.
- The tests only check the text output. The SVG is optional and not scored.
