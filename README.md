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

## Compare models

`scripts/bench.py` runs `wonka plan` and `wonka apply` on every open task issue
with each model, then scores each solution with `scripts/run-tests.sh` in
Wonka's container:

```bash
WONKA_CONFIG=~/Projects/Wonka/config.toml \
  python3 scripts/bench.py --models deepseek glm-high gemini-high --tasks 5 6 7
```

- A model is a profile, `provider:model`, or `NAME=config.toml` for a whole
  role setup.
- Each model gets its own config, workspace, and `bench/<model>/` branches,
  with `auto_merge = "never"`, so its pull requests stay drafts.
- `bench-results/results.csv` holds every metric, and
  `bench-results/summary.md` has one table per task and totals per model.
- A finished run is skipped; `--reset` runs it again, closing its earlier pull
  request and deleting its branch. `--report-only` rebuilds the tables.
- The Rust and C++ tasks need images for those toolchains in the Wonka config.
