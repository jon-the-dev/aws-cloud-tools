"""Tests for CLI functionality."""

<<<<<<< HEAD
import sys

=======
import os
from unittest.mock import patch

import click
>>>>>>> origin/main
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


<<<<<<< HEAD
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
=======
class TestSettingPrecedence:
    """Flags beat environment variables and config files, which beat defaults."""

    @pytest.fixture(autouse=True)
    def isolated_environment(self, tmp_path, monkeypatch):
        """Hide the developer's own settings; load_dotenv writes to os.environ."""
        clean = {
            k: v
            for k, v in os.environ.items()
            if k not in {"AWS_OUTPUT_FORMAT", "AWS_PROFILE", "VERBOSE", "DEBUG"}
        }
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
        with patch.dict(os.environ, clean, clear=True):
            yield

    def _config(self, *args, env=None):
        """Run a real command through the CLI and return the config it received."""
        seen = {}
        probe = click.Command(
            "probe",
            callback=click.pass_context(lambda ctx: seen.update(ctx.obj)),
        )
        with patch.dict(main.commands, {"probe": probe}):
            result = CliRunner().invoke(main, [*args, "probe"], env=env)
        assert result.exit_code == 0, result.output
        return seen["config"]

    def test_output_format_defaults_to_table(self):
        assert self._config().aws_output_format == "table"

    def test_output_format_from_environment(self):
        config = self._config(env={"AWS_OUTPUT_FORMAT": "json"})
        assert config.aws_output_format == "json"

    def test_output_format_from_config_option(self, tmp_path):
        config_file = tmp_path / "custom.env"
        config_file.write_text("AWS_OUTPUT_FORMAT=yaml\n")
        assert self._config("--config", str(config_file)).aws_output_format == "yaml"

    def test_output_format_from_file_written_by_configure(self, tmp_path):
        result = CliRunner().invoke(
            main, ["configure"], input="default\nus-east-1\ncsv\n4\n"
        )
        assert result.exit_code == 0, result.output
        assert (tmp_path / ".aws-cloud-utilities.env").exists()
        assert self._config().aws_output_format == "csv"

    @pytest.mark.parametrize("explicit", ["table", "csv"])
    def test_output_flag_beats_environment(self, explicit):
        config = self._config(
            "--output", explicit, env={"AWS_OUTPUT_FORMAT": "json"}
        )
        assert config.aws_output_format == explicit

    @pytest.mark.parametrize("name", ["verbose", "debug"])
    def test_boolean_settings(self, name):
        assert getattr(self._config(), name) is False
        assert getattr(self._config(env={name.upper(): "true"}), name) is True
        assert getattr(self._config(f"--{name}"), name) is True
        assert (
            getattr(self._config(f"--{name}", env={name.upper(): "false"}), name)
            is True
        )
>>>>>>> origin/main
