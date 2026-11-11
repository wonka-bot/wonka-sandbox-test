# feat(task-01): add a catalogue CRUD API in Rust

## Problem

The repository has no solution for task-01, an HTTP API that creates, reads, updates and deletes the titles of a streaming catalogue.

## Proposed change

Add a Rust program that serves a JSON API over HTTP and stores the titles in a SQLite database in the file `data.db` in the current folder. Create the file if it does not exist.

A title is a JSON object `{"id": <integer>, "name": <string>, "year": <integer>}`.

| Endpoint | Success | Errors |
|---|---|---|
| `POST /titles` | `201` and the new title | `400` |
| `GET /titles` | `200` and an array of every title by ascending id | |
| `GET /titles/{id}` | `200` and the title | `404` |
| `PUT /titles/{id}` | `200` and the updated title | `400`, `404` |
| `DELETE /titles/{id}` | `204` and no body | `404` |

- `POST` and `PUT` take a JSON body with a `name` and a `year`. Other fields, including `id`, are ignored.
- A body is valid when it is a JSON object whose `name` is a non-empty string and whose `year` is an integer from 1800 to 2100. Otherwise the response is `400`, even when the id does not exist.
- `PUT` replaces both the name and the year.
- Ids start at 1, and a deleted title's id is not reused.
- Every error response has the body `{"error": "<message>"}`, with any message.

### Running the program

With no arguments, the program starts the API on a free port on `127.0.0.1`. It then reads requests from stdin, one per line, sends each one to the API over HTTP, and writes each response to stdout before reading the next request.

A request line is `<METHOD> <path>`, optionally followed by a space and a JSON body that runs to the end of the line. A response line is `<status>`, followed by a space and the body when the body is not empty. Bodies are written as JSON on one line, with keys in any order.

With the arguments `serve <port>`, the program serves the API on that port until it is stopped, so it can be used with any HTTP client.

### Example

Input:

```text
POST /titles {"name": "Dark Harbor", "year": 2021}
POST /titles {"name": "Iron Tide", "year": 2019}
PUT /titles/1 {"name": "Dark Harbor", "year": 2022}
DELETE /titles/2
GET /titles/2
POST /titles {"name": "O'Brien", "year": 2020}
GET /titles
```

Output:

```text
201 {"id":1,"name":"Dark Harbor","year":2021}
201 {"id":2,"name":"Iron Tide","year":2019}
200 {"id":1,"name":"Dark Harbor","year":2022}
204
404 {"error":"title 2 not found"}
201 {"id":3,"name":"O'Brien","year":2020}
200 [{"id":1,"name":"Dark Harbor","year":2022},{"id":3,"name":"O'Brien","year":2020}]
```

## Acceptance criteria

- [ ] The program is a Cargo package named `sol-task-01` in `solutions/rust/sol-task-01/`.
- [ ] For each `NNN.in.txt` in `tasks/task-01/tests/`, running the program from an empty folder prints output that `tasks/task-01/check.py` accepts.
- [ ] Each request from stdin goes through the HTTP API, not straight to the database.
- [ ] `sol-task-01 serve <port>` answers the same requests from an HTTP client such as `curl`.
- [ ] Titles are stored in SQLite, not kept in memory.

## Out of scope

- Changing anything outside the solution folder.
- Crates other than an async runtime, an HTTP server, an HTTP client, `serde`, `serde_json` and a SQLite library, such as `tokio`, `axum`, `reqwest` and `rusqlite`.
- Paths and methods not listed above, and ids in a path that are not integers from 1 to 10^9.
- Request lines that do not follow the format above.

## Notes

- `check.py` compares JSON bodies after parsing them, so key order and whitespace do not matter, and it accepts any error message.
- A larger set of test files that is not in this repository will also score the solution.
- `make test-rust` builds and checks every Rust solution.
