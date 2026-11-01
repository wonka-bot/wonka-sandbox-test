# wonka-sandbox-test

Tasks for comparing models through Wonka. Each task has an issue template without a
language in `tasks/task-NN/issue.md`, input and expected-output files in
`tasks/task-NN/tests/`, and its solution goes in
`solutions/<language>/sol-task-NN/`.

```bash
make test-rust
make test-cpp
```

The commands need the compilers and vendored crates of the sandbox image.
