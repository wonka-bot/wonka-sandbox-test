#!/usr/bin/env python3
"""Run Wonka on the task issues with several models and compare them task by task.

    WONKA_CONFIG=~/.wonka/config.toml python3 scripts/bench.py deepseek glm-high

Each model is a profile that runs every role, with its own workspace and
`bench/<model>/` branches, and auto-merge off. Each run has its own config and
database in `bench-results/<model>/<issue>/` and starts fresh: it closes the
model's earlier pull request for the task, deletes its branch, its clone and its
database.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import time
import tomllib
from pathlib import Path

REPO = "wonka-bot/wonka-sandbox-test"
OUT = Path("bench-results").resolve()
ROLES = ["default", "plan", "review", "implement", "refactor", "rebase", "triage"]
ROLES += ["amend", "lessons", "commit", "pull_request", "reply"]
LANGUAGES = {"01": "rust", "02": "cpp", "03": "node", "04": "python", "05": "go"}
COLUMNS = ["model", "status", "cases", "criteria", "rounds", "steps", "minutes"]
COLUMNS += ["input", "output"]
DATABASE = "wonka.db"


def gh(*args: str) -> str:
    return subprocess.run(
        ["gh", *args], capture_output=True, text=True, check=False
    ).stdout


def dump_toml(data: dict, prefix: str = "") -> str:
    scalars = [
        f"{k} = {json.dumps(v)}" for k, v in data.items() if not isinstance(v, dict)
    ]
    text = "\n".join([f"[{prefix}]", *scalars, "", ""]) if prefix and scalars else ""
    for key, value in data.items():
        if isinstance(value, dict):
            text += dump_toml(value, f"{prefix}.{key}" if prefix else key)
    return text


def write_config(model: str, issue: int, base: Path) -> Path:
    """Point every role at `model`, in its own workspace, branches and database.

    The database holds the issue's plan and log, so one per run lets a reset
    start the task over by deleting it.
    """
    data = tomllib.loads(base.read_text())
    paths, github = data.setdefault("paths", {}), data.setdefault("github", {})
    for table, key in ((paths, "prompts"), (github, "app_key_file")):
        if key in table:  # relative to the config's folder, which changes
            table[key] = str((base.parent / table[key]).expanduser().resolve())
    data["roles"] = dict.fromkeys(ROLES, model)
    folder = OUT / model / str(issue)
    paths["workspace"] = str(OUT / model / "workspace")
    paths["database"] = str(folder / DATABASE)
    github.update(branch_prefix=f"bench/{model}/", auto_merge="never", draft="always")
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / "profiles").exists():
        (folder / "profiles").symlink_to(base.parent / "profiles")
    (folder / "config.toml").write_text(dump_toml(data))
    return folder / "config.toml"


def reset(model: str, issue: int) -> None:
    """Close the model's earlier pull request for the issue and delete its branch."""
    refs = gh("api", f"repos/{REPO}/git/matching-refs/heads/bench/{model}/{issue}-")
    for ref in json.loads(refs or "[]"):
        gh("pr", "close", ref["ref"].removeprefix("refs/heads/"), "-R", REPO)
        gh("api", "-X", "DELETE", f"repos/{REPO}/git/{ref['ref']}")
    shutil.rmtree(OUT / model / "workspace" / REPO / str(issue), ignore_errors=True)
    for path in (OUT / model / str(issue)).glob(f"{DATABASE}*"):
        path.unlink()


def wonka(config: Path, *args: str, output: Path) -> int:
    env = {**os.environ, "WONKA_CONFIG": str(config)}
    with output.open("w") as file:
        command = ["wonka", *args]
        return subprocess.run(
            command, stdout=file, stderr=file, env=env, check=False
        ).returncode


def issue_log(config: Path, issue: int, output: Path) -> dict | None:
    """Return the issue's log as `wonka status` prints it, or None without one."""
    env = {**os.environ, "WONKA_CONFIG": str(config)}
    command = ["wonka", "status", f"{REPO}#{issue}"]
    with output.open("w") as errors:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=errors,
            text=True,
            env=env,
            check=False,
        )
    if result.returncode or not result.stdout.strip():
        return None
    return json.loads(result.stdout)


def objects(value: object):
    if isinstance(value, dict):
        yield value
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            yield from objects(item)


def summarize(log: dict) -> dict:
    """Read what a run did from its log."""
    found = list(objects(log))
    rounds = log["runs"][-1]["rounds"] if log.get("runs") else []
    review = (
        next((r["review"] for r in reversed(rounds) if r.get("review")), None) or {}
    )
    criteria = review.get("criteria", [])
    return {
        "status": log.get("status", ""),
        "criteria": f"{sum(c['met'] for c in criteria)}/{len(criteria)}",
        "rounds": len(rounds),
        "steps": sum(
            len(o["requests"]) for o in found if isinstance(o.get("requests"), list)
        ),
        "input": sum(o["input_tokens"] for o in found if "input_tokens" in o),
        "output": sum(o["output_tokens"] for o in found if "output_tokens" in o),
    }


def run(model: str, base: Path, issue: int, task: str) -> dict:
    folder = OUT / model / str(issue)
    print(f"{model} {task}: running", flush=True)
    reset(model, issue)
    config = write_config(model, issue, base)
    start = time.monotonic()
    url = f"https://github.com/{REPO}/issues/{issue}"
    if wonka(config, "plan", url, output=folder / "plan.out") == 0:
        wonka(config, "apply", url, output=folder / "apply.out")
    row = {
        "model": model,
        "task": task,
        "minutes": round((time.monotonic() - start) / 60, 1),
    }
    if (log := issue_log(config, issue, folder / "status.out")) is not None:
        row |= summarize(log)
    language = LANGUAGES[task.removeprefix("task-")]
    tests = [
        "sandbox",
        f"{REPO}/{issue}",
        "--",
        "bash",
        "scripts/run-tests.sh",
        language,
    ]
    wonka(config, *tests, output=folder / "tests.out")
    cases = re.search(r"(\d+) passed, (\d+) failed", (folder / "tests.out").read_text())
    row["cases"] = f"{cases[1]}/{int(cases[1]) + int(cases[2])}" if cases else "-"
    (folder / "row.json").write_text(json.dumps(row))
    print(f"{model} {task}: {row}", flush=True)
    return row


def report() -> None:
    """Write summary.md: one table per task, from every model's latest run."""
    rows = [json.loads(path.read_text()) for path in OUT.glob("*/*/row.json")]
    lines = ["# Model comparison"]
    for task in sorted({row["task"] for row in rows}):
        lines += ["", f"## {task}", "", "| " + " | ".join(COLUMNS) + " |"]
        lines.append("|" + "---|" * len(COLUMNS))
        for row in sorted(
            (r for r in rows if r["task"] == task), key=lambda r: r["model"]
        ):
            lines.append("| " + " | ".join(str(row.get(c, "")) for c in COLUMNS) + " |")
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+", help="profiles from the Wonka config")
    parser.add_argument(
        "--tasks", nargs="*", type=int, help="issue numbers; all by default"
    )
    args = parser.parse_args()
    base = (
        Path(os.getenv("WONKA_CONFIG", "~/.wonka/config.toml")).expanduser().resolve()
    )
    issues = json.loads(gh("issue", "list", "-R", REPO, "--json", "number,title"))
    tasks = {
        issue["number"]: match[0]
        for issue in issues
        if (match := re.search(r"task-\d+", issue["title"]))
        and (not args.tasks or issue["number"] in args.tasks)
    }
    for model in args.models:
        for issue, task in sorted(tasks.items(), key=lambda item: item[1]):
            run(model, base, issue, task)
    report()


if __name__ == "__main__":
    main()
