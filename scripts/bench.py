#!/usr/bin/env python3
"""Run Wonka on sandbox tasks with several models and compare them task by task.

Each contender is a profile (or `<provider>:<model>`) that runs every role, or
`NAME=path/to/config.toml` for a whole role setup. Every contender gets its own
config, workspace, and branch prefix, with auto-merge off, so runs never share
a clone, a branch, or a pull request.

    python3 scripts/bench.py --models deepseek glm-high gemini --tasks 5 6 7
    python3 scripts/bench.py --models deepseek glm-high --jobs 2 --reset
    python3 scripts/bench.py --report-only

Results go to <out>/results.csv and <out>/summary.md; each run's console
output, log.json, and score are kept under <out>/<contender>/<issue>/.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROLES = (
    "default",
    "plan",
    "review",
    "implement",
    "refactor",
    "rebase",
    "triage",
    "amend",
    "lessons",
    "commit",
    "pull_request",
    "reply",
)
LANGUAGES = {
    "task-01": "rust",
    "task-02": "cpp",
    "task-03": "node",
    "task-04": "python",
    "task-05": "go",
}
FIELDS = [
    "contender",
    "issue",
    "task",
    "plan_exit",
    "apply_exit",
    "status",
    "outcome",
    "plan_s",
    "apply_s",
    "total_s",
    "runs",
    "rounds",
    "tests_green",
    "review_passed",
    "criteria_met",
    "criteria_total",
    "agent_steps",
    "tool_calls",
    "tool_errors",
    "limits_hit",
    "retries",
    "failed_requests",
    "input",
    "cache_read",
    "cache_write",
    "output",
    "tokens_total",
    "additions",
    "deletions",
    "cases_passed",
    "cases_failed",
    "pr",
]


def sh(command: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, text=True, capture_output=True, check=False, **kwargs
    )


def safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")


# ---- config --------------------------------------------------------------


def toml_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(item) for item in value) + "]"
    if isinstance(value, dict):
        pairs = (f"{json.dumps(k)} = {toml_value(v)}" for k, v in value.items())
        return "{" + ", ".join(pairs) + "}"
    raise TypeError(f"cannot write {value!r} to TOML")


def dump_toml(data: dict, prefix: str = "") -> str:
    scalars = {k: v for k, v in data.items() if not isinstance(v, dict)}
    tables = {k: v for k, v in data.items() if isinstance(v, dict)}
    lines = [f"[{prefix}]"] if prefix and scalars else []
    lines += [f"{json.dumps(k)} = {toml_value(v)}" for k, v in scalars.items()]
    text = "\n".join(lines) + ("\n\n" if lines else "")
    for key, table in tables.items():
        text += dump_toml(
            table, f"{prefix}.{json.dumps(key)}" if prefix else json.dumps(key)
        )
    return text


def contender_config(spec: str, base: Path, out: Path) -> tuple[str, Path, str]:
    """Write a contender's config; return its name, config path, branch prefix."""
    name, _, path = spec.partition("=")
    source = Path(path).expanduser().resolve() if path else base
    data = tomllib.loads(source.read_text())
    if not path:
        data["roles"] = {role: name for role in ROLES}
    name = safe(name)
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    paths = data.setdefault("paths", {})
    github = data.setdefault("github", {})
    # Wonka reads these relative to the config's folder, which changes here.
    for table, key in ((paths, "prompts"), (github, "app_key_file")):
        if key in table:
            table[key] = str((source.parent / Path(table[key]).expanduser()).resolve())
    paths["workspace"] = str(folder / "workspace")
    prefix = f"bench/{name}/"
    github.update(branch_prefix=prefix, auto_merge="never", draft="always")
    target = folder / "config.toml"
    target.write_text(dump_toml(data))
    profiles = folder / "profiles"
    if not profiles.exists() and (source.parent / "profiles").is_dir():
        profiles.symlink_to(source.parent / "profiles")
    return name, target, prefix


# ---- GitHub --------------------------------------------------------------


def reset_remote(repo: str, prefix: str, issue: int) -> None:
    """Close the contender's pull request for the issue and delete its branch."""
    refs = sh(
        [
            "gh",
            "api",
            f"repos/{repo}/git/matching-refs/heads/{prefix}{issue}-",
            "-q",
            ".[].ref",
        ]
    ).stdout.split()
    for ref in refs:
        branch = ref.removeprefix("refs/heads/")
        sh(["gh", "pr", "close", branch, "-R", repo])
        sh(["gh", "api", "-X", "DELETE", f"repos/{repo}/git/{ref}"])


def pull_request_size(repo: str, url: str | None) -> tuple[object, object]:
    if not url:
        return "", ""
    result = sh(["gh", "pr", "view", url, "-R", repo, "--json", "additions,deletions"])
    if result.returncode:
        return "", ""
    data = json.loads(result.stdout)
    return data["additions"], data["deletions"]


# ---- metrics -------------------------------------------------------------


def walk(value: object):
    if isinstance(value, dict):
        yield value
        for item in value.values():
            yield from walk(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk(item)


def metrics(log: dict) -> dict[str, object]:
    row: dict[str, object] = dict.fromkeys(
        [
            "input",
            "cache_read",
            "cache_write",
            "output",
            "agent_steps",
            "tool_calls",
            "tool_errors",
            "limits_hit",
            "retries",
            "failed_requests",
        ],
        0,
    )
    for entry in walk(log):
        if "input_tokens" in entry:
            details = entry.get("input_token_details") or {}
            read = details.get("cache_read", 0) or 0
            write = details.get("cache_creation", 0) or 0
            row["cache_read"] += read
            row["cache_write"] += write
            row["input"] += (entry.get("input_tokens") or 0) - read - write
            row["output"] += entry.get("output_tokens") or 0
        if isinstance(entry.get("requests"), list):
            row["agent_steps"] += len(entry["requests"])
            row["failed_requests"] += sum("failed" in r for r in entry["requests"])
            row["retries"] += entry.get("retries", 0)
            row["limits_hit"] += "limit" in entry
        if isinstance(entry.get("tool_calls"), list):
            row["tool_calls"] += len(entry["tool_calls"])
            row["tool_errors"] += sum(bool(c.get("error")) for c in entry["tool_calls"])
    row["tokens_total"] = sum(
        row[k] for k in ("input", "cache_read", "cache_write", "output")
    )
    runs = log.get("runs") or []
    row["runs"] = len(runs)
    row["status"] = log.get("status", "")
    row["pr"] = (log.get("pull_request") or {}).get("url", "")
    if runs:
        last = runs[-1]
        rounds = last.get("rounds") or []
        row["rounds"] = len(rounds)
        row["outcome"] = last.get("outcome") or last.get("error") or ""
        tests = next((r["tests"] for r in reversed(rounds) if r.get("tests")), None)
        review = next((r["review"] for r in reversed(rounds) if r.get("review")), None)
        row["tests_green"] = tests is not None and tests.get("exit_code") == 0
        row["review_passed"] = bool(review and review.get("passed"))
        criteria = (review or {}).get("criteria") or []
        row["criteria_met"] = sum(c.get("met", False) for c in criteria)
        row["criteria_total"] = len(criteria)
    return row


def score(
    config: Path, repo: str, issue: int, language: str, folder: Path
) -> tuple[object, object]:
    """Run the sandbox's own test cases on the clone, in Wonka's container."""
    result = sh(
        [
            "wonka",
            "sandbox",
            f"{repo}/{issue}",
            "--",
            "bash",
            "scripts/run-tests.sh",
            language,
        ],
        env={**os.environ, "WONKA_CONFIG": str(config)},
    )
    (folder / "score.txt").write_text(result.stdout + result.stderr)
    match = re.search(r"(\d+) passed, (\d+) failed", result.stdout)
    return (int(match[1]), int(match[2])) if match else ("", "")


# ---- one run -------------------------------------------------------------


def timed(
    command: list[str], config: Path, log_file: Path, timeout: int
) -> tuple[int, float]:
    start = time.monotonic()
    with log_file.open("w") as output:
        try:
            code = subprocess.run(
                command,
                stdout=output,
                stderr=subprocess.STDOUT,
                check=False,
                timeout=timeout,
                env={**os.environ, "WONKA_CONFIG": str(config)},
            ).returncode
        except subprocess.TimeoutExpired:
            code = -1
    return code, round(time.monotonic() - start, 1)


def run_one(
    name: str,
    config: Path,
    prefix: str,
    repo: str,
    issue: int,
    task: str,
    out: Path,
    args: argparse.Namespace,
) -> dict[str, object]:
    folder = out / name / str(issue)
    if (folder / "row.json").exists() and not args.reset:
        print(f"{name} #{issue}: already done, skipped (--reset to run again)")
        return json.loads((folder / "row.json").read_text())
    if args.reset:
        reset_remote(repo, prefix, issue)
        shutil.rmtree(folder, ignore_errors=True)
    workspace = out / name / "workspace" / repo / str(issue)
    shutil.rmtree(workspace, ignore_errors=True)
    folder.mkdir(parents=True, exist_ok=True)
    url = f"https://github.com/{repo}/issues/{issue}"

    print(f"{name} #{issue} ({task}): planning")
    plan_exit, plan_s = timed(
        ["wonka", "plan", url], config, folder / "plan.out", args.timeout
    )
    apply_exit, apply_s = -2, 0.0
    if plan_exit == 0:
        print(f"{name} #{issue} ({task}): applying")
        apply_exit, apply_s = timed(
            ["wonka", "apply", str(workspace / "plan.md")],
            config,
            folder / "apply.out",
            args.timeout,
        )
    log = {}
    if (workspace / "log.json").exists():
        shutil.copy(workspace / "log.json", folder / "log.json")
        log = json.loads((workspace / "log.json").read_text())
    if (workspace / "plan.md").exists():
        shutil.copy(workspace / "plan.md", folder / "plan.md")

    row: dict[str, object] = {
        "contender": name,
        "issue": issue,
        "task": task,
        "plan_exit": plan_exit,
        "apply_exit": apply_exit,
        "plan_s": plan_s,
        "apply_s": apply_s,
        "total_s": round(plan_s + apply_s, 1),
        **metrics(log),
    }
    row["additions"], row["deletions"] = pull_request_size(repo, row.get("pr"))
    language = LANGUAGES.get(task)
    if language and (workspace / "repo").is_dir() and not args.no_score:
        row["cases_passed"], row["cases_failed"] = score(
            config, repo, issue, language, folder
        )
    (folder / "row.json").write_text(json.dumps(row, indent=2))
    print(
        f"{name} #{issue}: {row.get('status')} in {row['total_s']}s, "
        f"cases {row.get('cases_passed', '?')}/{row.get('cases_failed', '?')} passed/failed"
    )
    return row


# ---- report --------------------------------------------------------------


def report(out: Path) -> None:
    rows = [json.loads(p.read_text()) for p in sorted(out.glob("*/*/row.json"))]
    if not rows:
        print("no results yet")
        return
    with (out / "results.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    columns = [
        "contender",
        "status",
        "cases",
        "review",
        "rounds",
        "agent_steps",
        "total_s",
        "tokens_total",
        "output",
        "+/-",
    ]
    lines = ["# Model comparison", ""]
    for task in sorted({r["task"] for r in rows}):
        lines += [
            f"## {task}",
            "",
            "| " + " | ".join(columns) + " |",
            "|" + "---|" * len(columns),
        ]
        task_rows = sorted(
            (r for r in rows if r["task"] == task),
            key=lambda r: (-(r.get("cases_passed") or 0), r.get("total_s") or 0),
        )
        for r in task_rows:
            cases = f"{r.get('cases_passed', '')}/{(r.get('cases_passed') or 0) + (r.get('cases_failed') or 0)}"
            review = f"{r.get('criteria_met', 0)}/{r.get('criteria_total', 0)}"
            cells = [
                r["contender"],
                r.get("status", ""),
                cases,
                review,
                r.get("rounds", ""),
                r.get("agent_steps", ""),
                r.get("total_s", ""),
                f"{r.get('tokens_total', 0):,}",
                f"{r.get('output', 0):,}",
                f"+{r.get('additions', '')}/-{r.get('deletions', '')}",
            ]
            lines.append("| " + " | ".join(map(str, cells)) + " |")
        lines.append("")

    lines += [
        "## Totals",
        "",
        "| contender | tasks green | cases | time (s) | tokens |",
        "|---|---|---|---|---|",
    ]
    for name in sorted({r["contender"] for r in rows}):
        mine = [r for r in rows if r["contender"] == name]
        green = sum(bool(r.get("tests_green") and r.get("review_passed")) for r in mine)
        passed = sum(r.get("cases_passed") or 0 for r in mine)
        total = passed + sum(r.get("cases_failed") or 0 for r in mine)
        seconds = round(sum(r.get("total_s") or 0 for r in mine))
        tokens = sum(r.get("tokens_total") or 0 for r in mine)
        lines.append(
            f"| {name} | {green}/{len(mine)} | {passed}/{total} | {seconds} | {tokens:,} |"
        )
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


# ---- main ----------------------------------------------------------------


def task_issues(repo: str, numbers: list[int]) -> list[tuple[int, str]]:
    found = json.loads(
        sh(
            [
                "gh",
                "issue",
                "list",
                "-R",
                repo,
                "--state",
                "open",
                "--limit",
                "100",
                "--json",
                "number,title",
            ]
        ).stdout
    )
    tasks = []
    for issue in found:
        match = re.search(r"task-\d+", issue["title"])
        if match and (not numbers or issue["number"] in numbers):
            tasks.append((issue["number"], match[0]))
    return sorted(tasks, key=lambda t: t[1])


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--repo", default="wonka-bot/wonka-sandbox-test")
    parser.add_argument(
        "--models",
        nargs="*",
        default=[],
        metavar="PROFILE[=CONFIG]",
        help="profile or provider:model for every role, or NAME=config.toml",
    )
    parser.add_argument(
        "--tasks",
        nargs="*",
        type=int,
        default=[],
        help="issue numbers; every open task-NN issue by default",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(os.getenv("WONKA_CONFIG") or "~/.wonka/config.toml").expanduser(),
    )
    parser.add_argument("--out", type=Path, default=Path("bench-results"))
    parser.add_argument("--jobs", type=int, default=1, help="runs at the same time")
    parser.add_argument(
        "--timeout", type=int, default=3 * 3600, help="seconds per plan or apply"
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="run again: close the earlier pull request and delete its branch",
    )
    parser.add_argument(
        "--no-score", action="store_true", help="skip run-tests.sh scoring"
    )
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.report_only:
        report(out)
        return
    if not args.models:
        parser.error("--models is required")
    tasks = task_issues(args.repo, args.tasks)
    if not tasks:
        sys.exit("no matching task issues")
    contenders = [
        contender_config(spec, args.config.resolve(), out) for spec in args.models
    ]
    jobs = [(c, t) for t in tasks for c in contenders]
    print(f"{len(jobs)} runs: {len(contenders)} contenders x {len(tasks)} tasks")
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = [
            pool.submit(run_one, *c, args.repo, issue, task, out, args)
            for c, (issue, task) in jobs
        ]
        for future in futures:
            try:
                future.result()
            except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
                print(f"run failed: {error!r}", file=sys.stderr)
    report(out)


if __name__ == "__main__":
    main()
