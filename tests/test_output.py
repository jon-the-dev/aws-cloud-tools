"""Tests that --output json, csv, and yaml put only parseable data on stdout."""

import csv
import importlib
import inspect
import io
import json
import pkgutil
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
import yaml
from click.testing import CliRunner

from aws_cloud_utilities import cli, commands
from aws_cloud_utilities.core import utils
from aws_cloud_utilities.core.utils import print_output

LONG_ARN = "arn:aws:iam::123456789012:role/service-role/" + "a-long-name-" * 12
ROWS = [
    {
        "Name": "first",
        "Arn": LONG_ARN,
        "Note": 'has, commas "quotes" and [red]tags[/red]',
    },
    {"Name": "naïve ✓", "Arn": "short", "Note": "two\nlines"},
]


def _parse(text: str, output_format: str):
    if output_format == "json":
        return json.loads(text)
    if output_format == "yaml":
        return yaml.safe_load(text)
    return list(csv.DictReader(io.StringIO(text, newline="")))


@pytest.fixture(autouse=True)
def restore_console():
    """The CLI points the shared console at stderr for structured formats."""
    yield
    utils.console.stderr = False


class TestPrintOutput:
    @pytest.mark.parametrize("output_format", ["json", "yaml", "csv"])
    def test_rows_round_trip_without_the_title(self, capsys, output_format):
        print_output(ROWS, output_format=output_format, title="Example Title")

        out = capsys.readouterr().out
        assert "Example Title" not in out
        assert _parse(out, output_format) == ROWS

    @pytest.mark.parametrize("output_format", ["json", "yaml", "csv"])
    def test_a_single_dict_round_trips(self, capsys, output_format):
        print_output(ROWS[0], output_format=output_format, title="Example Title")

        parsed = _parse(capsys.readouterr().out, output_format)
        assert parsed == ([ROWS[0]] if output_format == "csv" else ROWS[0])

    def test_csv_keeps_columns_missing_from_the_first_row(self, capsys):
        print_output([{"A": "1"}, {"A": "2", "B": "3"}], output_format="csv")

        assert _parse(capsys.readouterr().out, "csv") == [
            {"A": "1", "B": ""},
            {"A": "2", "B": "3"},
        ]

    def test_csv_writes_nested_values_as_json(self, capsys):
        nested = {"Tags": [{"Key": "it's"}], "Created": datetime(2026, 1, 2)}
        print_output([{"Name": "a", "Nested": nested}], output_format="csv")

        (row,) = _parse(capsys.readouterr().out, "csv")
        assert json.loads(row["Nested"]) == {
            "Tags": [{"Key": "it's"}],
            "Created": "2026-01-02 00:00:00",
        }

    def test_csv_of_no_rows_prints_nothing(self, capsys):
        print_output([], output_format="csv", title="Example Title")

        assert capsys.readouterr().out == ""

    def test_table_keeps_its_title(self, capsys):
        print_output([{"A": "1"}], output_format="table", title="Example Title")

        assert capsys.readouterr().out == (
            "\nExample Title\n+-----+\n|   A |\n+=====+\n|   1 |\n+-----+\n"
        )


COMMAND_MODULES = [m.name for m in pkgutil.iter_modules(commands.__path__)]


@pytest.mark.parametrize("name", COMMAND_MODULES)
def test_every_command_module_uses_the_shared_console(name):
    """A private Console would keep writing status text to stdout."""
    module = importlib.import_module(f"aws_cloud_utilities.commands.{name}")

    assert module.console is utils.console


def _run(clients, *args):
    """Run the real CLI with boto3 clients replaced by ``clients[service]``."""
    auth = MagicMock()
    auth.get_client.side_effect = lambda service, **_: clients[service]
    auth.session.client.side_effect = lambda service, **_: clients[service]
    with patch.object(cli, "AWSAuth", return_value=auth):
        result = CliRunner().invoke(cli.main, list(args))
    assert result.exit_code == 0, result.output
    return result


def _bucket_client():
    s3 = MagicMock()
    s3.list_buckets.return_value = {
        "Buckets": [{"Name": "logs", "CreationDate": datetime(2026, 1, 2)}]
    }
    s3.get_bucket_location.return_value = {"LocationConstraint": "us-west-2"}
    return {"s3": s3}


def _rds_client(instances):
    rds = MagicMock()
    rds.describe_db_instances.return_value = {"DBInstances": instances}
    return {"rds": rds}


DB_INSTANCE = {
    "DBInstanceIdentifier": "orders",
    "Engine": "mysql",
    "EngineVersion": "8.0",
    "DBInstanceClass": "db.t3.micro",
    "DBInstanceStatus": "available",
    "MultiAZ": False,
    "Endpoint": {"Address": "orders." + "x" * 90 + ".rds.amazonaws.com"},
}


class TestCommands:
    @pytest.mark.parametrize("output_format", ["json", "yaml", "csv"])
    def test_status_lines_go_to_stderr(self, output_format):
        result = _run(
            _bucket_client(),
            "--verbose",
            "--output",
            output_format,
            "s3",
            "list-buckets",
        )

        rows = _parse(result.stdout, output_format)
        assert [row["Bucket Name"] for row in rows] == ["logs"]
        assert "Listing S3 buckets" in result.stderr
        assert "Configuration:" in result.stderr

    def test_table_still_prints_everything_to_stdout(self):
        _run(_bucket_client(), "--output", "json", "s3", "list-buckets")
        result = _run(_bucket_client(), "--output", "table", "s3", "list-buckets")

        assert "Listing S3 buckets" in result.stdout
        assert "logs" in result.stdout
        assert result.stderr == ""

    @pytest.mark.parametrize("output_format", ["json", "yaml", "csv"])
    def test_rds_list_instances(self, output_format):
        result = _run(
            _rds_client([DB_INSTANCE]),
            "--output",
            output_format,
            "rds",
            "list-instances",
        )

        (row,) = _parse(result.stdout, output_format)
        assert row["Instance ID"] == "orders"
        assert row["Endpoint"] == DB_INSTANCE["Endpoint"]["Address"]

    @pytest.mark.parametrize(
        "args",
        [
            ["list"],
            ["stats", "--web-acl", "acl"],
            ["troubleshoot", "--web-acl", "acl"],
        ],
        ids=lambda args: args[0],
    )
    def test_waf_prints_and_saves_json(self, tmp_path, args):
        saved = tmp_path / "out.json"
        with patch("aws_cloud_utilities.commands.waf.WAFAnalyzer") as analyzer:
            waf = analyzer.return_value
            waf.list_web_acls.return_value = [{"Name": "acl", "Id": "1"}]
            waf.get_web_acl_details.return_value = {"Name": "acl", "Rules": []}
            waf.get_waf_metrics.return_value = {}
            waf.get_sampled_requests.return_value = []
            result = _run(
                {}, "--output", "json", "waf", *args, "--output-file", str(saved)
            )

        assert json.loads(result.stdout) == json.loads(saved.read_text())

    def test_iam_policy_document_stays_on_stdout(self):
        document = {"Statement": [{"Resource": LONG_ARN}]}
        iam = MagicMock()
        iam.get_policy.return_value = {
            "Policy": {
                "PolicyName": "p",
                "Arn": LONG_ARN,
                "Path": "/",
                "DefaultVersionId": "v1",
            }
        }
        iam.get_policy_version.return_value = {"PolicyVersion": {"Document": document}}

        result = _run(
            {"iam": iam}, "--output", "json", "iam", "policy-details", LONG_ARN
        )

        details, end = json.JSONDecoder().raw_decode(result.stdout)
        assert details["ARN"] == LONG_ARN
        assert json.loads(result.stdout[end:]) == document

    @pytest.mark.parametrize("output_format", ["json", "yaml"])
    def test_security_metrics_are_in_the_document(self, output_format):
        metrics = {"us-east-1": {"WAF": {"acl": {"BlockedRequests": 99}}}}
        with patch(
            "aws_cloud_utilities.commands.security._collect_security_metrics",
            return_value=metrics,
        ):
            result = _run(
                {},
                "--output",
                output_format,
                "security",
                "metrics",
                "--region",
                "us-east-1",
            )

        document = _parse(result.stdout, output_format)
        assert document["Metrics"] == metrics
        assert document["Errors"] == []
        assert document["Total Errors"] == 0

    @pytest.mark.parametrize("wait", [False, True])
    def test_stepfunctions_execute_reports_the_execution(self, wait):
        arn = "arn:aws:states:us-east-1:123456789012:execution:machine:run"
        client = MagicMock()
        client.start_execution.return_value = {"executionArn": arn}
        client.describe_execution.return_value = {
            "status": "SUCCEEDED",
            "output": '{"total": 3}',
        }
        args = ["execute", arn.replace(":execution:", ":stateMachine:")]
        result = _run(
            {"stepfunctions": client},
            "--output",
            "json",
            "stepfunctions",
            *args,
            *(["--wait"] if wait else []),
        )

        expected = {"Execution ARN": arn}
        if wait:
            expected.update(Status="SUCCEEDED", Output={"total": 3})
        assert json.loads(result.stdout) == expected

    def test_cur_setup_dry_run_prints_the_plan(self):
        steps = [{"action": "create_bucket", "resource": "cur-bucket"}]
        summary = {"region": "us-east-1", "dry_run": True, "steps": steps}
        with patch("aws_cloud_utilities.commands.billing.CURManager") as manager:
            manager.return_value.setup_cur.return_value = summary
            result = _run(
                {},
                "--output",
                "json",
                "billing",
                "cur-setup",
                "--bucket",
                "cur-bucket",
                "--dry-run",
            )

        assert json.loads(result.stdout) == summary

    def test_s3_encryption_summary(self, tmp_path):
        clients = _bucket_client()
        clients["s3"].get_bucket_encryption.return_value = {
            "ServerSideEncryptionConfiguration": {
                "Rules": [
                    {"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}
                ]
            }
        }
        result = _run(
            clients,
            "--output",
            "json",
            "s3",
            "analyze-encryption",
            "--output-file",
            str(tmp_path / "report.html"),
        )

        assert json.loads(result.stdout)["total_buckets"] == 1


class TestAskConfirmation:
    @pytest.mark.parametrize("to_stderr", [True, False])
    def test_prompt_follows_the_console(self, capsys, monkeypatch, to_stderr):
        monkeypatch.setattr("sys.stdin", io.StringIO("y\n"))
        utils.console.stderr = to_stderr

        assert utils.ask_confirmation("Delete it?") is True

        out, err = capsys.readouterr()
        assert "Delete it?" in (err if to_stderr else out)
        assert (out if to_stderr else err) == ""

    @pytest.mark.parametrize("name", COMMAND_MODULES)
    def test_no_module_prompts_with_click_directly(self, name):
        module = importlib.import_module(f"aws_cloud_utilities.commands.{name}")

        assert "click.confirm(" not in inspect.getsource(module)
