"""Put two run records side by side: python compare.py first.json second.json."""

import json
import sys
from pathlib import Path

from report import covered


def tools_called(record: dict) -> str:
    """The tools of a run, in order, read from its trace."""
    names = []
    for line in record["trace"]:
        if "→" in line:
            names.append(line.split(" · ")[1].split("(")[0].split(" →")[0])
    return " → ".join(names)


def rows(record: dict) -> list[tuple[str, str]]:
    """The facts we compare, as (label, value) pairs."""
    usage = record["usage"]
    return [
        ("engine", record["engine"]),
        ("writer", record.get("writer_model") or "-"),  # NEW
        ("stop", record["stop_reason"]),
        ("steps", str(record["steps"])),
        ("tool calls", str(record["tool_calls"])),
        ("input tokens", f"{usage['input_tokens']:,}"),
        ("output tokens", f"{usage['output_tokens']:,}"),
        ("thinking", f"{usage.get('thinking_tokens', 0):,}"),  # NEW
        ("cost (USD)", f"{record['cost_usd']:.5f}"),
        ("seconds", str(record["seconds"])),
        ("covered", covered(record)),
    ]


if __name__ == "__main__":
    a, b = (json.loads(Path(name).read_text()) for name in sys.argv[1:3])
    for (label, left), (_, right) in zip(rows(a), rows(b)):
        print(f"{label:14} {left:>18} {right:>18}")
    print("first tools: ", tools_called(a))
    print("second tools:", tools_called(b))
