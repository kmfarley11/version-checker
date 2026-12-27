"""Tests for the version_checker command line."""
import sys

import pytest

from version_checker import __version__, cli
from version_checker.constants import EXAMPLE_CONFIG, README_CONTENTS


@pytest.mark.parametrize("option, expected", [
    ("-e", EXAMPLE_CONFIG),
    ("--example-config", EXAMPLE_CONFIG),
    ("--readme", README_CONTENTS),
    ("--version", f"Version Checker Utility: {__version__}"),
])
def test_info_options_do_not_require_a_repo(mocker, caplog, option, expected):
    mocker.patch.object(sys, "argv", ["version_checker", option])
    get_repo = mocker.patch.object(cli, "_get_repo")

    cli.main()

    get_repo.assert_not_called()
    assert expected in caplog.text
