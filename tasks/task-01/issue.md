# feat(task-01): add a streaming catalogue in Rust

## Problem

The repository has no solution for task-01, a streaming catalogue.

## Proposed change

Add a Rust program that reads commands from stdin, one per line, applies them to a SQLite database in the file `data.db` in the current folder, and writes each result to stdout. Create the file if it does not exist.

| Command | Output |
|---|---|
| `ADD <name> <year>` | The new title's id |
| `GET <id>` | `<id> <name> <year>`, or `NOT_FOUND` |
| `UPDATE <id> <name> <year>` | `OK`, or `NOT_FOUND` |
| `DELETE <id>` | `OK`, or `NOT_FOUND` |
| `LIST` | One `<id> <name> <year>` line per title by ascending id, then `END` |

- Fields are separated by single spaces, and names contain no spaces.
- Ids start at 1, and a deleted title's id is not reused.

### Example

Input:

```text
ADD Dark_Harbor 2021
ADD Iron_Tide 2019
UPDATE 1 Dark_Harbor 2022
DELETE 2
GET 2
ADD O'Brien 2020
LIST
```

Output:

```text
1
2
OK
OK
NOT_FOUND
3
1 Dark_Harbor 2022
3 O'Brien 2020
END
```

## Acceptance criteria

- [ ] The program is a Cargo package named `sol-task-01` in `solutions/rust/sol-task-01/`.
- [ ] For each `NNN.in.txt` in `tasks/task-01/tests/`, running the program from an empty folder prints exactly the matching `NNN.out.txt`.
- [ ] Titles are stored in SQLite, not kept in memory.

## Out of scope

- Changing anything outside the solution folder.
- Any crate other than a SQLite library, such as `rusqlite`.
- Handling malformed input.

## Notes

- A larger set of test files that is not in this repository will also score the solution.
- `make test-rust` builds and checks every Rust solution.
