"""Tests for CLI functionality."""

import sys

import pytest
from click.testing import CliRunner

from aws_cloud_utilities import __version__
from aws_cloud_utilities.cli import handle_exception, main
from aws_cloud_utilities.core.exceptions import AWSError


def test_cli_help():
    """Test CLI help output."""
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "AWS Cloud Utilities" in result.output


def test_cli_version():
    """Test CLI version output."""
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_account_help():
    """Test account command help."""
    runner = CliRunner()
    result = runner.invoke(main, ["account", "--help"])
    assert result.exit_code == 0
    assert "Account information" in result.output


class TestHandleException:
    """Python calls sys.excepthook after the except block has ended."""

    def _handle(self, error):
        try:
            raise error
        except BaseException:
            exc_info = sys.exc_info()
        with pytest.raises(SystemExit) as exit_info:
            handle_exception(*exc_info)
        assert exit_info.value.code == 1

    def test_unexpected_error_prints_one_traceback(self, capsys):
        self._handle(RuntimeError("boom"))

        output = "".join(capsys.readouterr())
        assert output.count("Traceback") == 1
        assert "RuntimeError: boom" in output

    def test_known_error_prints_one_line(self, capsys):
        self._handle(AWSError("no access"))

        output = "".join(capsys.readouterr())
        assert "no access" in output
        assert "Traceback" not in output
