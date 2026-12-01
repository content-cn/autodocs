"""The command line."""

from autodocs_project.cli import main, to_markdown
from autodocs_project.writeup import FunctionNote, Writeup


def test_missing_key_exits_2(monkeypatch, capsys):
    """Without GEMINI_API_KEY the run doesn't start."""
    # The key is read once, in config.py; the command line checks that value.
    monkeypatch.setattr("autodocs_project.cli.API_KEY", "")
    assert main(["feat/x", "--repo", "."]) == 2
    assert "GEMINI_API_KEY" in capsys.readouterr().err


def test_markdown_lists_unknowns_or_says_nothing():
    """The write-up renders every section, including an empty 'could not determine'."""
    writeup = Writeup(title="feat: x", summary="s", changes=["c"], release_note="",
                      functions=[FunctionNote(path="a.py", function="f", body="empty",
                                              what_it_does="does f",
                                              docstring_updated=False)],
                      could_not_determine=[])
    text = to_markdown("feat/x", writeup)
    assert "- `a.py::f` (empty): does f" in text
    assert "## Could not determine\n- Nothing." in text
    assert "No user-visible change." in text
