<h1 align="center">wonka-sandbox-test</h1>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.12%2B-blue" alt="Python 3.12+">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-blue" alt="Apache 2.0 License"></a>
  <a href="https://github.com/moises-querol/wonka"><img src="https://img.shields.io/badge/made%20by-Wonka-7B3F00" alt="made by Wonka"></a>
</p>

Tasks for comparing models through [Wonka](https://github.com/moises-querol/wonka).
Each task has an issue in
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

`scripts/bench.py` runs `wonka plan` and `wonka apply` on the task issues with
each model, scores each solution with `scripts/run-tests.sh` in Wonka's
container, and writes one table per task to `bench-results/summary.md`:

```bash
WONKA_CONFIG=~/.wonka/config.toml \
  python3 scripts/bench.py deepseek glm-high gemini-high --tasks 5 6 7
```

The script needs write access to the repository, because it pushes branches, opens
and closes pull requests, and deletes branches. To run it on your own copy, change
`REPO` in `scripts/bench.py` and create an issue there from each `issue.md`.

Each model is a profile from the Wonka config and runs every role, on its own
`bench/<model>/` branches, with auto-merge off. Each run keeps its config,
database and Wonka's output in `bench-results/<model>/<issue>/`, and starts over:
it closes the model's earlier pull request for the task and deletes its
database, so the plan and log Wonka stored for the task go too. The Rust and C++ tasks need
images for those toolchains in the Wonka config.

## License

Licensed under the [Apache License 2.0](LICENSE).
