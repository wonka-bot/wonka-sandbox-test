"""Check a catalogue API's responses against a reference model.

Usage: python3 check.py <input> <actual>. Exits 0 when every response is accepted,
otherwise prints the reason and exits 1.

Each response line is `<status>` or `<status> <json>`. JSON bodies are compared
after parsing, so key order and whitespace are free. Error bodies must be an
object whose only key is "error", with any string message.
"""

import json
import sys

MIN_YEAR = 1800
MAX_YEAR = 2100


def fail(reason: str) -> None:
    print(reason)
    sys.exit(1)


def valid_title(body: str | None) -> dict | None:
    """Return {"name", "year"} when the body is a valid title, otherwise None."""
    if body is None:
        return None
    try:
        data = json.loads(body)
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    name = data.get("name")
    year = data.get("year")
    if not isinstance(name, str) or name == "":
        return None
    if not isinstance(year, int) or isinstance(year, bool):
        return None
    if not MIN_YEAR <= year <= MAX_YEAR:
        return None
    return {"name": name, "year": year}


def expected_responses(requests: list[str]) -> list[tuple[int, object]]:
    """Run the requests through the reference model. A body of ... means an error."""
    titles: dict[int, dict] = {}
    next_id = 1
    responses: list[tuple[int, object]] = []
    for request in requests:
        method, rest = request.split(" ", 1)
        path, _, body = rest.partition(" ")
        body = body if body else None
        parts = path.strip("/").split("/")
        if parts == ["titles"] and method == "GET":
            responses.append((200, [titles[i] for i in sorted(titles)]))
        elif parts == ["titles"] and method == "POST":
            title = valid_title(body)
            if title is None:
                responses.append((400, ...))
            else:
                titles[next_id] = {"id": next_id, **title}
                responses.append((201, titles[next_id]))
                next_id += 1
        elif len(parts) == 2 and parts[0] == "titles":
            tid = int(parts[1])
            if method == "GET":
                responses.append((200, titles[tid]) if tid in titles else (404, ...))
            elif method == "PUT":
                title = valid_title(body)
                if title is None:
                    responses.append((400, ...))
                elif tid not in titles:
                    responses.append((404, ...))
                else:
                    titles[tid] = {"id": tid, **title}
                    responses.append((200, titles[tid]))
            elif method == "DELETE":
                if tid in titles:
                    del titles[tid]
                    responses.append((204, None))
                else:
                    responses.append((404, ...))
            else:
                raise ValueError(f"unsupported request in test input: {request!r}")
        else:
            raise ValueError(f"unsupported request in test input: {request!r}")
    return responses


def main() -> None:
    with open(sys.argv[1], encoding="utf-8") as f:
        requests = [line for line in f.read().split("\n") if line]
    expected = expected_responses(requests)

    with open(sys.argv[2], encoding="utf-8") as f:
        text = f.read()
    if text and not text.endswith("\n"):
        fail("output must end with a newline")
    lines = text.split("\n")[:-1]
    if len(lines) != len(expected):
        fail(f"expected {len(expected)} response lines, got {len(lines)}")

    for line_no, (line, request, (status, body)) in enumerate(
        zip(lines, requests, expected), start=1
    ):
        head, _, raw = line.partition(" ")
        where = f"line {line_no} ({request})"
        if not head.isdigit():
            fail(f"{where}: expected `<status>` or `<status> <json>`, got {line!r}")
        if int(head) != status:
            fail(f"{where}: expected status {status}, got {head}")
        if body is None:
            if raw:
                fail(f"{where}: expected no body after {status}, got {raw!r}")
            continue
        try:
            actual = json.loads(raw)
        except ValueError:
            fail(f"{where}: body is not valid JSON: {raw!r}")
        if body is ...:
            if not (
                isinstance(actual, dict)
                and list(actual) == ["error"]
                and isinstance(actual["error"], str)
            ):
                fail(f'{where}: expected {{"error": "<message>"}}, got {raw!r}')
        elif actual != body:
            fail(f"{where}: expected {json.dumps(body)}, got {raw}")


if __name__ == "__main__":
    main()
