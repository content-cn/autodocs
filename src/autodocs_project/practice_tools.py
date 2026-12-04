"""Throwaway tools: they only read the practice/ folder."""

from pathlib import Path

# The folder the tools may read. It is found by walking up from
# this file until a folder holds practice/, so it works from
# steps/ and from src/ alike.
PRACTICE_ROOT = next(
    folder / "practice"
    for folder in Path(__file__).resolve().parents
    if (folder / "practice").is_dir()
)


# A tool that reads files must not read everything. Resolve the
# path, and refuse it if it points outside practice/.
def safe_path(path: str) -> Path | None:
    """Resolve a path inside practice/, or None if it points outside it."""
    full = (PRACTICE_ROOT / path).resolve()
    return full if full.is_relative_to(PRACTICE_ROOT) else None


def count_lines(path: str) -> int:
    """Return the number of lines in one file under practice/ (path like 'app/main.py')."""
    full = safe_path(path)
    if full is None or not full.is_file():
        # For now we keep it simple; a later session turns this into
        # a proper error result.
        return -1
    return len(full.read_text().splitlines())


def list_directory(path: str = ".") -> list[str]:
    """List the files and folders in one folder under practice/ ('.' is the top)."""
    full = safe_path(path)
    if full is None or not full.is_dir():
        return []
    return sorted(
        p.name + ("/" if p.is_dir() else "") for p in full.iterdir()
    )


# NEW: a third tool. Its docstring says where counting starts,
# and the code must agree with it.
def show_line(path: str, line_number: int) -> str:
    """Return one line of a file under practice/. line_number starts at 1 (the first line)."""
    full = safe_path(path)
    if full is None or not full.is_file():
        return ""
    lines = full.read_text().splitlines()
    # Python lists count from 0, the tool counts from 1; any
    # other number gives an empty string.
    return (
        lines[line_number - 1] if 1 <= line_number <= len(lines) else ""
    )


if __name__ == "__main__":
    # The plain functions, called directly.
    print(list_directory("app"))
    print(count_lines("app/main.py"))
    print(count_lines("data/sample.csv"))
    # A path that escapes practice/ gets nothing back.
    print(count_lines("../pyproject.toml"))
