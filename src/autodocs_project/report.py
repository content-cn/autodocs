"""Turn saved run records into one table: python report.py <folder> ..."""

import json
import sys
from pathlib import Path


def covered(record: dict) -> str:
    """How many changed functions the write-up covers, out of how many."""
    changed = record["changed"]["functions"]
    written = record["writeup"]["functions"] if record["writeup"] else []
    named = {f"{f['path']}::{f['function']}" for f in written}
    return f"{sum(name in named for name in changed)}/{len(changed)}"


def row(folder: Path, record: dict) -> str:
    """One line of the table."""
    return (f"| {folder.name} | {record['branch']} | {record['stop_reason']} "
            f"| {record['steps']} | {record['tool_calls']} ({record['tool_errors']}) "
            f"| {record['cost_usd']:.5f} | {covered(record)} "
            f"| {len(record['corrections'])} |")


if __name__ == "__main__":
    print("| Folder | Branch | Stop | Steps | Calls (errors) | USD | Covered | Fixed |")
    print("|---|---|---|---|---|---|---|---|")
    for name in sys.argv[1:]:
        for path in sorted(Path(name).glob("*.json")):
            record = json.loads(path.read_text())
            # Older records have no error count or corrections.
            if "corrections" in record:
                print(row(Path(name), record))
