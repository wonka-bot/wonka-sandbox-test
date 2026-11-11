# wonka-sandbox-test

Tasks for comparing models through Wonka. Each task has an issue in
`tasks/task-NN/issue.md`, input and expected-output files in
`tasks/task-NN/tests/`, and its solution goes in
`solutions/<language>/sol-task-NN/`. A task with more than one correct answer has a
`check.py` that scores the output instead of an expected-output file.

| Task | Language | Problem |
|---|---|---|
| task-01 | Rust | Catalogue CRUD API over HTTP, stored in SQLite |
| task-02 | C++ | Rectangular minimum-cost assignment |
| task-03 | Node.js | Delaunay triangulation, with an optional SVG drawing |
| task-04 | Python + NumPy | Game of Life, with an optional HTML animation |
| task-05 | Go | Dining philosophers, with an optional SVG timeline |

```bash
make test-rust
make test-cpp
make test-go
make test-node
make test-python
```

The commands need the sandbox image's toolchains.
