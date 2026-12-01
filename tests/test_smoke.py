"""The environment works."""

import autodocs_project


def test_package_imports():
    """The package can be imported."""
    assert autodocs_project.__doc__
