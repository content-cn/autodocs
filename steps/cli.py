"""Command line: python cli.py <branch> documents one branch and saves a run record."""

import argparse
import json
import logging
import os  # NEW
import subprocess  # NEW
import sys
import time  # NEW
from datetime import UTC, datetime
from pathlib import Path

from agent import Limits, run_agent  # CHANGED
# CHANGED: validate also needs the price list.
from config import (
    API_KEY,
    MODEL_NAME,
    PRICES_USD_PER_MILLION,
    REPOS_DIR,  # NEW
    RUNS_DIR,
    SHOPLITE_REPO,
    WORK_ROOT,
)
from intake import IntakeError, import_bundle  # NEW
from llm import GeminiClient
from repo_tools import Workspace, make_repo_tools
from tools import FailureInjector
from tracing import Tracer  # NEW
from writeup import Writeup, correct_against_facts  # CHANGED

GOAL = ("Document the branch '{branch}' (compared with '{base}'): write the pull request "
        "write-up and fix any missing or wrong docstrings of the functions it changes.")


# NEW: a problem found before the run starts.
class InputError(Exception):
    """The run would fail before it starts; caught before any money is spent."""


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Read the command-line options."""
    parser = argparse.ArgumentParser(prog="cli.py", description=__doc__)
    parser.add_argument("branch", help="branch to document, e.g. feat/coupon-stacking")
    parser.add_argument("--repo", default=str(SHOPLITE_REPO), help="local clone of the target repo")
    parser.add_argument("--bundle", help="a git bundle; replaces --repo")  # NEW
    parser.add_argument("--base", default="main", help="branch to compare against")
    parser.add_argument("--max-steps", type=int, default=12, help="hard step cap")
    parser.add_argument("--budget-tokens", type=int, default=60_000)  # NEW
    parser.add_argument("--max-seconds", type=float, default=300)  # NEW
    # NEW: choose who runs the loop. Ours stays the default.
    parser.add_argument("--engine", choices=["hand", "langchain"], default="hand")
    parser.add_argument("--writer-model", help="a stronger model for the answer")  # NEW
    parser.add_argument("--out", default=str(RUNS_DIR), help="folder for run records")
    return parser.parse_args(argv)


# NEW: everything that can be checked without calling the model.
def validate(args: argparse.Namespace, api_key: str, model: str) -> None:
    """Raise InputError if this run cannot succeed."""
    if not api_key:
        raise InputError("GEMINI_API_KEY is not set (put it in .env)")
    # CHANGED: the writer needs a price too.
    for name in filter(None, [model, args.writer_model]):
        if name not in PRICES_USD_PER_MILLION:
            raise InputError(f"no price recorded for {name}")
    # CHANGED: all three limits.
    if args.max_steps < 1 or args.budget_tokens < 1_000 or args.max_seconds < 10:
        raise InputError("limits too small: steps >= 1, tokens >= 1,000, seconds >= 10")
    repo = Path(args.repo)
    if not (repo / ".git").exists():
        raise InputError(f"{repo} is not a git repository")
    # Ask git whether both branches exist.
    for ref in (args.branch, args.base):
        found = subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet", ref],
            cwd=repo,
            capture_output=True,
        )
        if found.returncode != 0:
            raise InputError(f"branch '{ref}' does not exist in {repo}")
    # git diff --quiet ends with 0 when there is nothing different.
    diff = subprocess.run(
        ["git", "diff", "--quiet", f"{args.base}...{args.branch}"], cwd=repo
    )
    if diff.returncode == 0:
        raise InputError(
            f"'{args.branch}' has no changes compared with '{args.base}'"
        )


def to_markdown(branch: str, writeup: Writeup) -> str:
    """Render the write-up as a PR description plus release note."""
    lines = [f"# {writeup.title}", "", writeup.summary, "", "## Changes"]
    lines += [f"- {change}" for change in writeup.changes]
    lines += ["", "## Functions"]
    # CHANGED: each function line shows its body status.
    lines += [f"- `{f.path}::{f.function}` ({f.body}): {f.what_it_does}"
              for f in writeup.functions]
    lines += ["", "## Could not determine"]
    lines += [f"- {item}" for item in writeup.could_not_determine] or ["- Nothing."]
    lines += ["", "## Release note", writeup.release_note or "No user-visible change."]
    return "\n".join(lines) + "\n"


# CHANGED: the work of a run, apart from reading the command line.
def run_and_record(args: argparse.Namespace, api_key: str, log=print) -> dict:
    """Run AutoDocs on one branch, save the run record and return it."""
    safe_name = args.branch.replace("/", "_")
    workspace = Workspace(args.repo, args.branch, args.base, WORK_ROOT / safe_name)
    goal = GOAL.format(branch=args.branch, base=args.base)
    # CHANGED: the limits and the failure switch go into the loop.
    limits = Limits(args.max_steps, args.budget_tokens, args.max_seconds)
    failures = FailureInjector(os.environ.get("AUTODOCS_FAIL_TOOL_CALLS", ""))
    log(f"AutoDocs ({args.engine}) · {args.branch} vs {args.base} · {MODEL_NAME} · "
          f"cap {limits.max_steps} steps, {limits.budget_tokens:,} tokens")
    started = time.monotonic()
    tools = make_repo_tools(workspace)
    tracer = Tracer()  # NEW: off unless the Langfuse keys are set
    with tracer.run(f"autodocs {args.branch}", goal) as finish_trace:
        if args.engine == "langchain":
            # Imported only when chosen, because it is slow to load.
            from langchain_agent import run_langchain_agent

            run = run_langchain_agent(goal, tools, Writeup, limits, log)
        else:
            client = GeminiClient(api_key, MODEL_NAME)
            writer = None
            if args.writer_model:
                writer = GeminiClient(api_key, args.writer_model)
            run = run_agent(client, goal, tools, Writeup, limits, failures,
                            log, writer, tracer)
        finish_trace(output=run.stop_reason,
                     metadata={"cost_usd": round(run.cost_usd, 6)})
    tracer.flush()  # send the trace before the program ends

    # NEW: correct the write-up from facts before anything is saved.
    changed = workspace.changed_functions()
    corrections = []
    if run.writeup:
        corrections = correct_against_facts(run.writeup, changed["unparseable"])
    for line in corrections:
        log(f"corrected: {line}")

    record = {
        "branch": args.branch, "base": args.base, "model": MODEL_NAME,
        "engine": args.engine,
        "writer_model": args.writer_model,  # NEW
        "seconds": round(time.monotonic() - started, 1),  # NEW
        "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "stop_reason": run.stop_reason, "steps": run.steps, "tool_calls": run.tool_calls,
        "tool_errors": run.tool_errors,
        "limits": vars(limits),  # NEW
        "usage": vars(run.usage), "cost_usd": round(run.cost_usd, 6),
        # NEW: one line of the bill for each model.
        "usage_by_model": {m: vars(u) for m, u in run.usage_by_model.items()},
        "markdown": to_markdown(args.branch, run.writeup) if run.writeup else None,
        "changed": changed,  # CHANGED
        "corrections": corrections,  # NEW
        "writeup": run.writeup.model_dump() if run.writeup else None,
        "docstrings": workspace.docstring_status(),
        "docstring_patch": workspace.docstring_patch(), "trace": run.trace,
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # CHANGED: a failed run keeps its own file, so it is never overwritten.
    name = safe_name if run.writeup else f"{safe_name}.failed"
    (out / f"{name}.json").write_text(json.dumps(record, indent=2) + "\n")
    if run.writeup:
        (out / f"{safe_name}.md").write_text(record["markdown"])
    thinking = run.usage.thinking_tokens
    log(f"Stop: {run.stop_reason} · {run.steps} steps · {run.tool_calls} tool calls "
        f"({run.tool_errors} errors) · "
        f"{run.usage.input_tokens:,} in / {run.usage.output_tokens:,} out / "
        f"{thinking:,} thinking tokens · ${run.cost_usd:.5f}")
    return record


# CHANGED: main only reads the command line and starts the run.
def main(argv: list[str] | None = None) -> int:
    """Run AutoDocs on one branch from the command line."""
    args = parse_args(argv)
    logging.getLogger("google_genai.types").setLevel(logging.ERROR)  # SDK chatter on tool turns
    try:
        # NEW: with a bundle, make our own copy before anything else.
        if args.bundle:
            args.repo = str(import_bundle(args.bundle, REPOS_DIR))
            print(f"Local copy of the bundle: {args.repo}")
        validate(args, API_KEY, MODEL_NAME)
    except (InputError, IntakeError) as exc:  # CHANGED
        print(f"Not started: {exc}", file=sys.stderr)
        return 2
    return 0 if run_and_record(args, API_KEY)["writeup"] else 1


if __name__ == "__main__":
    sys.exit(main())
