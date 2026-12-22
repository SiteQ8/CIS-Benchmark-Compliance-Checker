"""
Command-line interface for CIS Benchmark Compliance Checker.
"""

import json
import os

import click

from .auditors.ubuntu_auditor import UbuntuAuditor
from .reports.csv_reporter import CSVReporter
from .reports.html_reporter import HTMLReporter
from .reports.json_reporter import JSONReporter
from .utils.system_detection import detect_os

REPORTERS = {'html': HTMLReporter, 'json': JSONReporter, 'csv': CSVReporter}
WORDS = {'pass': ('PASS', 'green'), 'fail': ('FAIL', 'red'), 'error': ('ERROR', 'red'), 'skip': ('SKIP', 'yellow')}


@click.group()
@click.version_option(version="1.0.0")
def main():
    """Check an Ubuntu server against a few recommendations of the CIS Benchmark."""


def show(result):
    word, colour = WORDS[result.status]
    click.echo(click.style(f"{word:<6}", fg=colour) + f"{result.check_id:<9}{result.title}")


@main.command()
@click.option('--profile', help='Name written in the report, for example ubuntu_22_04. Default: the system it runs on')
@click.option('--level', type=click.IntRange(1, 2), default=1, show_default=True,
              help='Benchmark level written in the report. It does not filter the checks')
@click.option('--output', type=click.Path(), default='./reports', show_default=True, help='Folder for the reports')
@click.option('--format', 'formats', type=click.Choice(['html', 'json', 'csv']), default=('html',), multiple=True,
              help='Report format, can be given more than once. Default: html')
@click.option('--verbose', is_flag=True, help='Print what was found by each check')
def audit(profile, level, output, formats, verbose):
    """Run the checks and write a report."""
    system = detect_os()
    if not system.startswith('ubuntu'):
        click.secho(f"This system is {system}. The checks are written for Ubuntu, so read the result with care.", fg='yellow')

    os.makedirs(output, exist_ok=True)
    auditor = UbuntuAuditor(profile or system, level)
    click.echo(f"{auditor.BENCHMARK}\n")
    for result in auditor.run_all_checks():
        show(result)
        if verbose:
            click.echo(f"      {result.description}")

    json_path = os.path.join(output, "audit_results.json")
    auditor.export_results(json_path)
    with open(json_path, 'r', encoding='utf-8') as f:
        audit_data = json.load(f)

    click.echo(f"\nScore: {auditor.get_compliance_score():.1f}%")
    click.echo(f"Results: {json_path}")
    for kind in dict.fromkeys(formats):
        if kind != 'json':
            path = os.path.join(output, f"compliance_report.{kind}")
            REPORTERS[kind]().generate(audit_data, path)
            click.echo(f"Report: {path}")


@main.command()
@click.option('--checks', help='Check numbers separated by commas. Default: every failed check')
def remediate(checks):
    """Print the fix for each failed check. Nothing on the system is changed."""
    wanted = {c.strip() for c in checks.split(',')} if checks else None
    failed = [r for r in UbuntuAuditor(detect_os()).run_all_checks()
              if r.status == 'fail' and (wanted is None or r.check_id in wanted)]
    if not failed:
        click.echo("Nothing to fix, none of these checks failed.")
        return
    for result in failed:
        click.echo(f"{result.check_id} {result.title}")
        click.echo(f"    {result.remediation}")
    click.echo("\nTry each fix on a test machine first, then run the audit again.")


@main.command()
@click.option('--input', 'input_path', required=True, type=click.Path(exists=True), help='audit_results.json of an earlier audit')
@click.option('--format', 'output_format', type=click.Choice(['html', 'json', 'csv']), required=True, help='Output format')
@click.option('--output', 'output_path', help='File to write')
def report(input_path, output_format, output_path):
    """Write a report from the results of an earlier audit."""
    with open(input_path, 'r', encoding='utf-8') as f:
        audit_data = json.load(f)
    output_path = output_path or f"compliance_report.{output_format}"
    REPORTERS[output_format]().generate(audit_data, output_path)
    click.echo(f"Report: {output_path}")


@main.command('list-items')
def list_items():
    """List the checks."""
    click.echo(f"{UbuntuAuditor.BENCHMARK}\n")
    for check_id, title, _ in UbuntuAuditor.CHECKS:
        click.echo(f"{check_id:<9}{title}")


if __name__ == '__main__':
    main()
