"""Command line: python -m autodocs_project <branch> [--repo <path> | --bundle <file>]."""

import argparse
import json
import logging
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from autodocs_project.agent import Limits, run_agent
from autodocs_project.config import (
    API_KEY,
    MODEL_NAME,
    PRICES_USD_PER_MILLION,
    REPOS_DIR,
    RUNS_DIR,
    SHOPLITE_REPO,
    WORK_ROOT,
    WRITER_MODEL,
)
from autodocs_project.intake import IntakeError, import_bundle
from autodocs_project.llm import GeminiClient
from autodocs_project.repo_tools import Workspace, make_repo_tools
from autodocs_project.tools import FailureInjector
from autodocs_project.tracing import Tracer
from autodocs_project.writeup import Writeup, correct_against_facts

GOAL = ("Document the branch '{branch}' (compared with '{base}'): write the pull request "
        "write-up and fix any missing or wrong docstrings of the functions it changes.")


class InputError(Exception):
    """The run would fail before it starts; caught before any money is spent."""


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Read the command-line options."""
    parser = argparse.ArgumentParser(prog="autodocs_project", description=__doc__)
    parser.add_argument("branch", help="branch to document, e.g. feat/coupon-stacking")
    parser.add_argument("--repo", default=str(SHOPLITE_REPO),
                        help="path to a local clone of the target repo")
    parser.add_argument("--bundle", help="a git bundle file: a local copy is made from it first, "
                                         "and --repo is ignored")
    parser.add_argument("--base", default="main", help="branch to compare against")
    parser.add_argument("--max-steps", type=int, default=12, help="hard step cap")
    parser.add_argument("--budget-tokens", type=int, default=60_000, help="run token budget")
    parser.add_argument("--max-seconds", type=float, default=300, help="wall-clock limit")
    parser.add_argument("--writer-model", default=WRITER_MODEL or None,
                        help="a stronger model for the final write-up only (default: same model)")
    parser.add_argument("--engine", choices=["hand", "langchain"], default="hand",
                        help="the hand-written loop, or the same agent on LangChain")
    parser.add_argument("--out", default=str(RUNS_DIR), help="folder for run records")
    return parser.parse_args(argv)


def validate(args: argparse.Namespace, api_key: str | None, model: str) -> None:
    """Check everything that can be checked for free, before the first model call."""
    if not api_key:
        raise InputError("GEMINI_API_KEY is not set (copy .env.example to .env)")
    for name in filter(None, [model, getattr(args, "writer_model", None)]):
        if name not in PRICES_USD_PER_MILLION:
            raise InputError(f"no price recorded for {name}; "
                             f"known: {sorted(PRICES_USD_PER_MILLION)}")
    if args.max_steps < 1 or args.budget_tokens < 1_000 or args.max_seconds < 10:
        raise InputError("limits too small: need max-steps ≥ 1, budget ≥ 1,000, seconds ≥ 10")
    repo = Path(args.repo)
    if not (repo / ".git").exists():
        raise InputError(f"{repo} is not a git repository")
    for ref in (args.branch, args.base):
        found = subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref], cwd=repo,
                               capture_output=True, check=False)
        if found.returncode != 0:
            raise InputError(f"branch '{ref}' does not exist in {repo}")
    diff = subprocess.run(["git", "diff", "--quiet", f"{args.base}...{args.branch}"], cwd=repo,
                          check=False)
    if diff.returncode == 0:
        raise InputError(f"'{args.branch}' has no changes compared with '{args.base}'")


def to_markdown(branch: str, writeup: Writeup) -> str:
    """Render the write-up as a PR description plus release note."""
    lines = [f"# {writeup.title}", "", writeup.summary, "", "## Changes"]
    lines += [f"- {change}" for change in writeup.changes]
    lines += ["", "## Functions"]
    lines += [f"- `{f.path}::{f.function}` ({f.body}): {f.what_it_does}"
              for f in writeup.functions]
    lines += ["", "## Could not determine"]
    lines += [f"- {item}" for item in writeup.could_not_determine] or ["- Nothing."]
    lines += ["", "## Release note", writeup.release_note or "No user-visible change."]
    return "\n".join(lines) + "\n"


LANGCHAIN_GAPS = ("the token budget, the time limit, the give-up guard, failure injection "
                  "and per-call tracing")


def run_engine(args: argparse.Namespace, api_key: str, model: str, goal: str,
               workspace: Workspace, limits: Limits, failures: FailureInjector, log,
               tracer: Tracer):
    """Run the chosen engine: the hand loop (default) or the same agent on LangChain."""
    if args.engine == "langchain":
        # Session 5 found this: the framework port enforces only the step cap. Say so, every time.
        print(f"Warning: the LangChain engine enforces only the step cap. Not enforced: "
              f"{LANGCHAIN_GAPS}. Use --engine hand (the default) for those.", file=sys.stderr)
        from autodocs_project.langchain_agent import run_langchain_agent  # heavy import
        return run_langchain_agent(api_key, model, goal, make_repo_tools(workspace), Writeup,
                                   limits, log=log)
    writer = GeminiClient(api_key, args.writer_model) if args.writer_model else None
    return run_agent(GeminiClient(api_key, model), goal, make_repo_tools(workspace), Writeup,
                     limits, failures, log=log, writer=writer, tracer=tracer)


def run_and_record(args: argparse.Namespace, api_key: str, model: str, log=print,
                   work_dir: Path = WORK_ROOT) -> dict:
    """Run AutoDocs on one branch, save the run record, and return it (CLI and app share this)."""
    safe_name = args.branch.replace("/", "_")
    workspace = Workspace(args.repo, args.branch, args.base, Path(work_dir) / safe_name)
    limits = Limits(args.max_steps, args.budget_tokens, args.max_seconds)
    failures = FailureInjector(os.environ.get("AUTODOCS_FAIL_TOOL_CALLS", ""))
    log(f"AutoDocs ({args.engine}) · {args.branch} vs {args.base} · {model} · "
        f"cap {limits.max_steps} steps, {limits.budget_tokens:,} tokens, "
        f"{limits.max_seconds:.0f} s")
    goal = GOAL.format(branch=args.branch, base=args.base)
    started = time.monotonic()
    tracer = Tracer()  # off unless the Langfuse keys are set
    with tracer.run(f"autodocs {args.branch}", goal) as finish_trace:
        run = run_engine(args, api_key, model, goal, workspace, limits, failures, log, tracer)
        finish_trace(output=run.writeup.model_dump() if run.writeup else run.stop_reason,
                     metadata={"stop_reason": run.stop_reason, "steps": run.steps,
                               "cost_usd": round(run.cost_usd, 6), "model": model})
    tracer.flush()  # a short command would otherwise exit before the trace is sent

    changed = workspace.changed_functions()
    corrections = (correct_against_facts(run.writeup, changed["unparseable"])
                   if run.writeup else [])
    for line in corrections:
        log(f"corrected: {line}")
    record = {
        "branch": args.branch, "base": args.base, "model": model, "engine": args.engine,
        "writer_model": getattr(args, "writer_model", None),
        "duration_s": round(time.monotonic() - started, 1),
        "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "stop_reason": run.stop_reason, "steps": run.steps, "tool_calls": run.tool_calls,
        "tool_errors": run.tool_errors, "limits": vars(limits),
        "usage": vars(run.usage), "cost_usd": round(run.cost_usd, 6),
        "usage_by_model": {name: vars(used) for name, used in run.usage_by_model.items()},
        "changed": changed, "corrections": corrections,
        "writeup": run.writeup.model_dump() if run.writeup else None,
        "markdown": to_markdown(args.branch, run.writeup) if run.writeup else None,
        "docstrings": workspace.docstring_status(),  # path::function -> status and docstring
        "docstring_patch": workspace.docstring_patch(), "trace": run.trace,
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # A run without a write-up keeps its own file, so a later success never hides it.
    name = safe_name if run.writeup else f"{safe_name}.failed-{record['finished_at'][11:19]}"
    (out / f"{name.replace(':', '')}.json").write_text(json.dumps(record, indent=2) + "\n")
    if run.writeup:
        (out / f"{safe_name}.md").write_text(record["markdown"])
    log(f"Stop: {run.stop_reason} · {run.steps} steps · {run.tool_calls} tool calls "
        f"({run.tool_errors} errors) · {run.usage.input_tokens:,} in / "
        f"{run.usage.output_tokens + run.usage.thinking_tokens:,} out tokens · "
        f"${run.cost_usd:.5f}")
    return record


def main(argv: list[str] | None = None) -> int:
    """Run AutoDocs on one branch and save the run record, whatever happens."""
    args = parse_args(argv)
    logging.getLogger("google_genai.types").setLevel(logging.ERROR)  # SDK chatter on tool turns
    model = os.environ.get("AUTODOCS_MODEL", MODEL_NAME)
    try:
        if args.bundle:  # local copy first: the run never touches the uploaded file
            args.repo = str(import_bundle(Path(args.bundle), REPOS_DIR))
            print(f"Local copy of the bundle: {args.repo}")
        validate(args, API_KEY, model)
    except (InputError, IntakeError) as exc:
        print(f"Not started: {exc}", file=sys.stderr)
        return 2
    record = run_and_record(args, API_KEY, model)
    return 0 if record["writeup"] else 1
