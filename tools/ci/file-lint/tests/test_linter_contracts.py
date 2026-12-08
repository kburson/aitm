"""Run the locked Markdown and YAML executables from the file-check lane."""

from pathlib import Path
from shutil import copyfile

import pytest
from file_checks import FILE_TOOLS, LinterCli

TOOLS = Path(__file__).resolve().parents[1]


@pytest.fixture
def staged_linter(tmp_path):
    config = tmp_path / FILE_TOOLS
    config.mkdir(parents=True)
    for name in (".markdownlint-cli2.yaml", "yamllint.yaml"):
        copyfile(TOOLS / name, config / name)
    return LinterCli(
        tmp_path,
        (TOOLS / "node_modules/.bin/markdownlint-cli2").resolve(strict=True),
        (TOOLS / ".venv/bin/yamllint").resolve(strict=True),
    )


def test_configured_markdown_cli_checks_literal_files_without_nested_config(
    staged_linter, tmp_path, capfd
):
    relative = Path("docs/reference [v1].MD")
    path = tmp_path / relative
    path.parent.mkdir()
    (path.parent / ".markdownlint.yaml").write_text(
        "default: false\n", encoding="utf-8"
    )
    # The source checkout has an untracked neighbor and a local config override.
    (path.parent / "untracked.md").write_text(
        "Untracked bad Markdown\n", encoding="utf-8"
    )
    path.write_text("# Reference\n", encoding="utf-8")
    assert staged_linter.markdown([relative]) is None
    capfd.readouterr()

    path.write_text(
        "# Reference\n\n<!-- markdownlint-disable MD024 -->\n\n"
        "## Duplicate\n\n## Duplicate\n",
        encoding="utf-8",
    )
    failure = staged_linter.markdown([relative])
    capture = capfd.readouterr()
    assert failure is not None and failure.exit_code == 1
    assert "docs/reference [v1].MD" in capture.err
    assert "MD024" in capture.err


def test_configured_yaml_cli_checks_dash_prefixed_path_and_rejects_warning(
    staged_linter, tmp_path, capfd
):
    relative = Path("-settings.yaml")
    path = tmp_path / relative
    path.write_text("setting: true\n", encoding="utf-8")
    assert staged_linter.yaml([relative]) is None
    capfd.readouterr()

    path.write_text("setting: yes\n", encoding="utf-8")
    failure = staged_linter.yaml([relative])
    capture = capfd.readouterr()
    assert failure is not None and failure.exit_code == 2
    assert "./-settings.yaml" in capture.out
    # The native CLI renders rule IDs differently in terminals and GitHub Actions.
    assert any(
        "warning" in line and ("(truthy)" in line or "[truthy]" in line)
        for line in capture.out.splitlines()
    ), capture.out
