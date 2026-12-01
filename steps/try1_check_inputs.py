"""Demo: four runs that can't succeed, each refused before any model call."""

import argparse
import sys

from cli_1_check_inputs import InputError, validate

from autodocs_project.config import SHOPLITE_REPO

SHOP = sys.argv[1] if len(sys.argv) > 1 else str(SHOPLITE_REPO)


def args(branch, base="main", repo=SHOP):
    """The options a command line would give."""
    return argparse.Namespace(branch=branch, base=base, repo=repo, max_steps=12, out="runs")


for options, key, model in [(args("feat/coupon-stacking"), None, "gemini-3.5-flash-lite"),
                            (args("feat/coupon-stacking"), "set", "gemini-9-ultra"),
                            (args("feat/nope"), "set", "gemini-3.5-flash-lite"),
                            (args("main"), "set", "gemini-3.5-flash-lite")]:
    try:
        validate(options, key, model)
        print("would start")
    except InputError as exc:
        print("Not started:", str(exc).replace(SHOP, "../shoplite"))
