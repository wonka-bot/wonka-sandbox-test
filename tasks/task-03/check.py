"""Accept any valid Delaunay triangulation of the input points.

Usage: python3 check.py <input> <actual>. Exits 0 when the output is accepted,
otherwise prints the reason and exits 1. All arithmetic is exact.
"""

import sys


def fail(reason: str) -> None:
    print(reason)
    sys.exit(1)


def orient(p, q, r) -> int:
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def incircle(a, b, c, d) -> int:
    """Positive when d is strictly inside the circle through counter-clockwise a, b, c."""
    rows = []
    for p in (a, b, c):
        x, y = p[0] - d[0], p[1] - d[1]
        rows.append((x, y, x * x + y * y))
    (ax, ay, aw), (bx, by, bw), (cx, cy, cw) = rows
    return ax * (by * cw - bw * cy) - ay * (bx * cw - bw * cx) + aw * (bx * cy - by * cx)


def hull_cycle(points):
    """Counter-clockwise hull indices, keeping points that lie on hull edges."""
    order = sorted(range(len(points)), key=lambda i: points[i])

    def chain(indices):
        out = []
        for i in indices:
            while len(out) >= 2 and orient(points[out[-2]], points[out[-1]], points[i]) < 0:
                out.pop()
            out.append(i)
        return out

    lower = chain(order)
    upper = chain(reversed(order))
    return lower[:-1] + upper[:-1]


def main() -> None:
    with open(sys.argv[1]) as f:
        data = f.read().split()
    n = int(data[0])
    points = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]

    with open(sys.argv[2]) as f:
        text = f.read()
    if not text.endswith("\n"):
        fail("output must end with a newline")
    lines = text.split("\n")[:-1]
    if not lines:
        fail("empty output")
    try:
        count = int(lines[0])
        triangles = [tuple(int(v) for v in line.split(" ")) for line in lines[1:]]
    except ValueError:
        fail("output is not integers separated by single spaces")
    if count != len(triangles):
        fail(f"first line says {count} triangles, found {len(triangles)} lines")

    degenerate = n < 3 or all(orient(points[0], points[1], p) == 0 for p in points)
    if degenerate:
        if count != 0:
            fail("the points are collinear, so the answer is 0 triangles")
        return

    edges = {}
    used = set()
    area = 0
    for line_no, tri in enumerate(triangles, start=2):
        if len(tri) != 3 or len(set(tri)) != 3 or not all(1 <= v <= n for v in tri):
            fail(f"line {line_no}: need three distinct ids in 1..{n}")
        a, b, c = (v - 1 for v in tri)
        o = orient(points[a], points[b], points[c])
        if o == 0:
            fail(f"line {line_no}: the triangle has zero area")
        if o < 0:
            b, c = c, b
        area += abs(o)
        used.update((a, b, c))
        for e, opposite in (((a, b), c), ((b, c), a), ((c, a), b)):
            if e in edges:
                fail(f"line {line_no}: edge {e[0] + 1}-{e[1] + 1} is covered twice on the same side")
            edges[e] = opposite

    if len(used) != n:
        missing = next(i for i in range(n) if i not in used)
        fail(f"point {missing + 1} is not a vertex of any triangle")

    hull = hull_cycle(points)
    hull_area = sum(
        orient(points[hull[0]], points[hull[i]], points[hull[i + 1]])
        for i in range(1, len(hull) - 1)
    )
    if area != hull_area:
        fail("the triangles do not exactly cover the convex hull")

    boundary = {e for e in edges if (e[1], e[0]) not in edges}
    expected = {(hull[i], hull[(i + 1) % len(hull)]) for i in range(len(hull))}
    if boundary != expected:
        fail("the outer edges of the triangulation are not the convex hull")

    for (a, b), c in edges.items():
        if a < b and (b, a) in edges:
            d = edges[(b, a)]
            if incircle(points[a], points[b], points[c], points[d]) > 0:
                fail(
                    f"not Delaunay: point {d + 1} is inside the circle of triangle "
                    f"{a + 1} {b + 1} {c + 1}"
                )


if __name__ == "__main__":
    main()
