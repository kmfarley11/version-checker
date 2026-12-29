"""CLI tests for comparison base selection."""

import git
import pytest

from version_checker import cli


@pytest.mark.parametrize(
    "args, env_base, config_base, expected",
    [
        (["--base", "cli"], "env", "project", "cli"),
        (["-b", "cli"], None, "project", "cli"),
        ([], "env", "project", "env"),
        ([], None, "origin/release%next", "origin/release%next"),
        ([], None, "", "origin/main"),
        ([], None, None, "origin/main"),
    ],
)
def test_comparison_base(tmp_path, monkeypatch, mocker, args, env_base, config_base, expected):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "BASE", env_base)
    monkeypatch.setattr(cli.sys, "argv", ["version_checker", *args])
    config = "[bumpversion]\ncurrent_version = 1.0.0\n"
    if config_base is not None:
        config += f"\n[version_checker]\nbase = {config_base}\n"
    (tmp_path / ".bumpversion.cfg").write_text(config, encoding="utf-8")

    repo = mocker.patch.object(cli, "_get_repo").return_value
    repo.working_tree_dir = str(tmp_path)
    repo.commit.side_effect = lambda ref: ref
    check = mocker.patch.object(cli, "do_check")

    cli.main()

    assert check.call_args.args[0] == expected


def test_unknown_configured_base_fails_without_falling_back(tmp_path, monkeypatch, caplog):
    monkeypatch.chdir(tmp_path)
    git.Repo.init(tmp_path)
    monkeypatch.setattr(cli, "BASE", None)
    monkeypatch.setattr(cli.sys, "argv", ["version_checker"])
    (tmp_path / ".bumpversion.cfg").write_text(
        "[bumpversion]\ncurrent_version = 1.0.0\n[version_checker]\nbase = missing\n",
        encoding="utf-8",
    )

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 1
    assert "Unknown base ref: missing" in caplog.text
