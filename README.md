# AWS Cloud Utilities v2

[![CI](https://github.com/jon-the-dev/aws-cloud-tools/actions/workflows/ci.yml/badge.svg)](https://github.com/jon-the-dev/aws-cloud-tools/actions/workflows/ci.yml) [![Security Checks](https://github.com/jon-the-dev/aws-cloud-tools/actions/workflows/security-checks.yml/badge.svg)](https://github.com/jon-the-dev/aws-cloud-tools/actions/workflows/security-checks.yml) ![PyPI](https://img.shields.io/pypi/v/aws-cloud-utilities) ![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white) ![pipenv](https://img.shields.io/badge/pipenv-3776AB?logo=python&logoColor=white) ![License](https://img.shields.io/github/license/jon-the-dev/aws-cloud-tools) ![Issues](https://img.shields.io/github/issues/jon-the-dev/aws-cloud-tools) ![Last Commit](https://img.shields.io/github/last-commit/jon-the-dev/aws-cloud-tools)

One CLI for the AWS chores that otherwise live in a folder of one-off scripts: finding `gp2` volumes to move to `gp3`, auditing S3 encryption, bulk-downloading CloudWatch logs, setting up a Cost and Usage Report, or moving a domain between accounts.

## Why this exists

I kept rewriting the same boto3 scripts. Each one had its own flags, its own idea of how to pick a profile, and its own output. This repo folds them into a single installable command with shared handling for profiles, regions, and output formats, so a task I solved once stays solved.

It doesn't replace the AWS CLI. It covers jobs that take several API calls, a loop over every region, or a report at the end.

## Installation

Requires Python 3.12 or newer.

```bash
pip install aws-cloud-utilities
```

Or from source:

```bash
git clone https://github.com/jon-the-dev/aws-cloud-tools.git
cd aws-cloud-tools
pip install -e .
```

## Quickstart

This one needs no AWS credentials. It reads the IP ranges AWS publishes:

```bash
aws-cloud-utilities networking ip-summary --service CLOUDFRONT
```

```text
AWS IP Ranges Overview
+---------------------+---------------------+
| Key                 | Value               |
+=====================+=====================+
| Sync Token          | 1798015025          |
+---------------------+---------------------+
| Create Date         | 2026-12-23-08-37-05 |
+---------------------+---------------------+
| Total IPv4 Prefixes | 10899               |
+---------------------+---------------------+
| Total IPv6 Prefixes | 7092                |
+---------------------+---------------------+
| Unique Services     | 1                   |
+---------------------+---------------------+
| Unique Regions      | 19                  |
+---------------------+---------------------+

IP Ranges by Service
+------------+-------------+
| Service    |   IP Ranges |
+============+=============+
| CLOUDFRONT |         252 |
+------------+-------------+
```

The per-region table that follows is trimmed here. With credentials configured, check which account you're pointed at before running anything else:

```bash
aws-cloud-utilities --profile my-profile account info
```

## Examples

```bash
# Inventory all resources in your account
aws-cloud-utilities inventory scan

# Preview a Cost and Usage Report setup without creating anything
aws-cloud-utilities billing cur-setup --bucket my-cur-bucket --dry-run

# Collect spot prices, then rank the cheapest instances
aws-cloud-utilities costops spot-pricing --region us-east-1 --output-dir ./spot-data
aws-cloud-utilities costops spot-analysis ./spot-data

# Troubleshoot MySQL RDS connection issues
aws-cloud-utilities rds troubleshoot-mysql my-mysql-db

# Download the last 7 days of a CloudWatch log group
aws-cloud-utilities logs download /aws/lambda/my-function --days 7

# Collect security metrics (WAF, GuardDuty, Security Hub)
aws-cloud-utilities security metrics

# Analyze S3 encryption (generates an HTML report)
aws-cloud-utilities s3 analyze-encryption --workers 20
```

More in the [documentation](https://jon-the-dev.github.io/aws-cloud-tools/).

## Command Structure

The CLI follows a hierarchical structure similar to the AWS CLI:

```
aws-cloud-utilities [GLOBAL-OPTIONS] <service> <operation> [OPTIONS]
```

### Global Options

- `--profile`: AWS profile to use
- `--region`: AWS region
- `--output`: Output format (table, json, yaml, csv)
- `--verbose`: Enable verbose logging
- `--debug`: Enable debug mode

## Command Index

Every command group and its operations. Invoke as
`aws-cloud-utilities <group> <command> [OPTIONS]`.

| Group | Purpose |
|-------|---------|
| [`account`](#account) | Account information and management |
| [`awsconfig`](#awsconfig) | AWS Config compliance monitoring |
| [`bedrock`](#bedrock) | Amazon Bedrock model management |
| [`billing`](#billing) | Billing and Cost & Usage Report (CUR) management |
| [`cloudformation`](#cloudformation) | CloudFormation management and backup |
| [`cloudfront`](#cloudfront) | CloudFront distribution management |
| [`costops`](#costops) | Cost optimization and pricing analysis |
| [`dynamodb`](#dynamodb) | DynamoDB cost and capacity analysis |
| [`ecr`](#ecr) | Elastic Container Registry management |
| [`iam`](#iam) | IAM management and auditing |
| [`inventory`](#inventory) | Resource discovery and inventory |
| [`logs`](#logs) | CloudWatch Logs management and processing |
| [`networking`](#networking) | Networking and IP-range utilities |
| [`rds`](#rds) | RDS management and troubleshooting |
| [`route53`](#route53) | Route 53 domain and hosted zone migration between accounts |
| [`s3`](#s3) | S3 bucket and object management |
| [`security`](#security) | Security monitoring and certificates |
| [`stepfunctions`](#stepfunctions) | Step Functions management and monitoring |
| [`support`](#support) | Trusted Advisor and AWS support tools |
| [`waf`](#waf) | WAF management and troubleshooting |

### account

- `info` — Get AWS account information
- `contact-info` — Get AWS account contact information
- `detect-control-tower` — Detect AWS Control Tower or Landing Zone deployments
- `regions` — List all available AWS regions
- `service-regions` — List available regions for a specific AWS service
- `limits` — Get AWS service limits and usage
- `validate` — Validate AWS credentials and permissions

### awsconfig

- `download` — Download and process AWS Config files from S3 into CSV or JSON
- `show-rules` — Show AWS Config rules with compliance metrics
- `list-rules` — List AWS Config rules with basic information
- `compliance-status` — Compliance status summary across rules and resources
- `compliance-checker` — Comprehensive compliance checker for various resource types

### bedrock

- `list-models` — List Amazon Bedrock foundation models across regions
- `model-details` — Get detailed information about a specific Bedrock model
- `list-custom-models` — List custom Bedrock models
- `list-model-jobs` — List Bedrock model customization jobs
- `regions` — List regions where Amazon Bedrock is available

### billing

- `cur-setup` — Provision an end-to-end CUR data source: bucket, policy, and Parquet report **(new)**
- `cur-list` — List all existing Cost and Usage Reports
- `cur-details` — Show detailed configuration for a specific CUR report
- `cur-create` — Create a new Cost and Usage Report (CUR 2.0)
- `cur-delete` — Delete a Cost and Usage Report
- `cur-validate-bucket` — Validate S3 bucket permissions for CUR delivery

### cloudformation

- `backup` — Backup CloudFormation stacks and templates across regions
- `list-stacks` — List CloudFormation stacks with details
- `stack-details` — Get detailed information about a specific stack

### cloudfront

- `update-logging` — Enable logging on distributions and optionally set up alarms
- `list-distributions` — List CloudFront distributions with configuration details
- `distribution-details` — Get detailed information about a specific distribution
- `invalidate` — Invalidate distribution cache by domain name or distribution ID

### costops

- `pricing` — Get AWS pricing information for services
- `cost-analysis` — Analyze AWS costs using Cost Explorer
- `ebs-optimization` — Analyze EBS volumes for cost optimization opportunities
- `usage-metrics` — Get detailed usage metrics for a specific AWS service
- `spot-pricing` — Collect and analyze EC2 spot pricing across regions
- `spot-analysis` — Analyze collected spot pricing to find cheapest options

### dynamodb

- `cost-analysis` — Analyze DynamoDB tables for capacity usage and estimated monthly cost

### ecr

- `copy-image` — Copy a Docker image from any registry to AWS ECR
- `list-repositories` — List ECR repositories with details
- `list-images` — List images in an ECR repository
- `create-repository` — Create a new ECR repository
- `delete-repository` — Delete an ECR repository
- `get-login` — Get Docker login command for ECR or execute login directly

### iam

- `audit` — Audit IAM roles and policies, saving them locally
- `list-roles` — List IAM roles with details
- `list-policies` — List IAM policies
- `role-details` — Get detailed information about a specific IAM role
- `policy-details` — Get detailed information about a specific IAM policy

### inventory

- `scan` — Comprehensive AWS resource inventory scan across services and regions
- `workspaces` — Generate a WorkSpaces inventory report with optional metrics
- `services` — List all supported services for inventory scanning
- `download-all` — Download comprehensive inventory of all AWS resources

### logs

- `list-groups` — List CloudWatch log groups with details
- `download` — Download logs for a specific log group or all groups
- `set-retention` — Set retention policy for a log group
- `delete-group` — Delete a CloudWatch log group
- `combine` — Combine multiple log files into a single sorted file
- `aggregate` — Aggregate log files into larger files for efficient processing

### networking

- `ip-ranges` — Download and analyze AWS IP ranges
- `ip-summary` — Show summary statistics of AWS IP ranges

### rds

- `troubleshoot-mysql` — Troubleshoot MySQL RDS connection issues
- `list-instances` — List RDS instances in the current region

### route53

- `list-domains` — List registered domains with expiry, auto-renew, transfer lock, and public zone presence
- `migration-status` — Show where each domain and hosted zone stands and which step is next
- `backup` — Snapshot every hosted zone and registered domain in the source account
- `transfer` — Transfer domain registration from the source account to the destination account
- `migrate-zone` — Recreate the hosted zone in the destination, copy records, and repoint the registrar
- `cleanup` — Delete the old source hosted zone once the registrar points at the destination

### s3

- `list-buckets` — List S3 buckets with region and optional size information
- `create-bucket` — Create a new S3 bucket with optional configuration
- `download` — Download objects from a bucket with parallel processing
- `nuke-bucket` — Completely delete a bucket and all its contents (including versions)
- `bucket-details` — Get comprehensive details about a bucket
- `delete-versions` — Delete object versions from a bucket
- `restore-objects` — Restore objects from Glacier or other archive classes
- `analyze-encryption` — Analyze bucket encryption configurations (parallel)

### security

- `metrics` — Collect security metrics from WAF, GuardDuty, and Security Hub
- `create-certificate` — Create an ACM certificate with Route53 DNS validation
- `list-certificates` — List ACM certificates with details

### stepfunctions

- `list` — List all Step Functions state machines
- `describe` — Get detailed information about a state machine
- `execute` — Start an execution of a state machine
- `list-executions` — List executions of a state machine
- `logs` — Show CloudWatch logs for an execution

### support

- `check-level` — Check AWS support level using different methods
- `severity-levels` — List available support severity levels
- `cases` — List AWS support cases
- `services` — List AWS services available for support cases
- `trusted-advisor cost-savings` — Analyze Trusted Advisor cost optimization opportunities

### waf

- `list` — List all Web ACLs in the account
- `stats` — Get comprehensive WAF statistics for troubleshooting
- `troubleshoot` — Generate a comprehensive WAF troubleshooting report

## Configuration

Create a `.env` file in your project directory or home directory:

```env
AWS_PROFILE=default
AWS_DEFAULT_REGION=us-east-1
WORKERS=4
```

## Security and credentials

The tool uses the standard boto3 credential chain: profiles, environment variables, SSO, or an instance role. It never asks for access keys and doesn't store them. Don't put keys in the `.env` file above; use it for a profile name and region.

A `.env` in the current directory is loaded automatically and can set `AWS_PROFILE`, so run `account info` first if you're in an unfamiliar directory.

Most commands only read. Some create, change, or delete resources, including `s3 nuke-bucket`, `logs delete-group`, `ecr delete-repository`, `cloudfront update-logging`, and the `route53` migration commands. The docs list [every command that writes](https://jon-the-dev.github.io/aws-cloud-tools/commands/#commands-that-write-or-delete) and which ones have a `--dry-run`. Use a read-only role, such as one with the AWS managed `ReadOnlyAccess` policy, for anything that only reports.

Reports, inventories, and downloaded logs are written to local disk and can contain account IDs, ARNs, and log data. Check them before sharing.

## Known limitations

- The package is beta. Tests run against mocked AWS clients on Linux, macOS, and Windows, not against live accounts.
- `--output json`, `yaml`, and `csv` print a title, and sometimes progress lines, before the data for many commands. Long CSV and YAML lines also wrap at the terminal width. `route53 list-domains` is an exception and prints clean data.
- `AWS_OUTPUT_FORMAT` has no effect. Pass `--output` instead.
- Not every write command has a `--dry-run` or a confirmation prompt.
- Trusted Advisor checks and support cases need a paid AWS Support plan.
- `ecr copy-image` needs a local Docker installation.

## Publishing

This package is published to PyPI as
[`aws-cloud-utilities`](https://pypi.org/project/aws-cloud-utilities/). Release
publishing is handled by GitHub Actions through PyPI trusted publishing. See
[Publishing to PyPI](docs/development/publishing.md) for the release checklist
and recovery notes.

## Development

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/jon-the-dev/aws-cloud-tools.git
cd aws-cloud-tools

# Install in development mode
pip install -e ".[dev]"
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=aws_cloud_utilities

# Run specific test file
pytest tests/test_cli.py
```

### Code Quality

```bash
# Format code
black aws_cloud_utilities tests

# Lint code
flake8 aws_cloud_utilities tests

# Type checking
mypy aws_cloud_utilities
```

## Migration from v1

If you're migrating from the original script collection, see our [Migration Guide](docs/getting-started/migration.md) for detailed instructions.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

- [GitHub Issues](https://github.com/jon-the-dev/aws-cloud-tools/issues)
- [Documentation](https://github.com/jon-the-dev/aws-cloud-tools/tree/main/docs)

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history and changes.
