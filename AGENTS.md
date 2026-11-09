# Layout

- `tasks/task-NN/issue.md` is the task's issue. Tasks 01 and 02 leave the language open;
  later tasks name it.
- `tasks/task-NN/tests/` holds each task's `NNN.in.txt` and `NNN.out.txt` files.
- `tasks/task-NN/check.py`, when present, scores the output in place of `NNN.out.txt`,
  because the task has more than one correct answer.
- `solutions/<language>/sol-task-NN/` holds a task's solution.

# Rules

- Change only the solution folder the issue names.
- Do not change the test files, the checkers, the Makefile, or the scripts.

# Commands

Build a language's solutions and run them against their test files:

```bash
make test-rust
make test-cpp
make test-go
make test-node
make test-python
```

A solution must print exactly the expected output, or output that `check.py`
accepts. Each test case runs from an empty temporary folder, with a 10 second limit.
