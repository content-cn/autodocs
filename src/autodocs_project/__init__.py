"""AutoDocs: an agent that documents a finished branch (built session by session)."""


def main() -> None:
    """The autodocs-project command: run AutoDocs on one branch."""
    from autodocs_project.cli import main as run

    raise SystemExit(run())
