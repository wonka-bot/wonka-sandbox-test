# Layout

- `tasks/task-NN/issue.md` is the task's issue template, without a language.
- `tasks/task-NN/tests/` holds each task's `NNN.in.txt` and `NNN.out.txt` files.
- `solutions/<language>/sol-task-NN/` holds a task's solution.

# Rules

- Change only the solution folder the issue names.
- Do not change the test files, the Makefile, or the scripts.

# Commands

Build a language's solutions and run them against their test files:

```bash
make test-rust
make test-cpp
```

A solution must print exactly the expected output. Each test case runs from an
empty temporary folder.
