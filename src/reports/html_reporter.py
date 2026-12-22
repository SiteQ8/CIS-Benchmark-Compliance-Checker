"""
HTML report for CIS compliance audits.
"""

import os
import re
from datetime import datetime
from typing import Dict

from jinja2 import Environment

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Benchmark report, {{ profile }}</title>
<style>
:root { --ink: #1f2233; --soft: #565a70; --line: #d9dae3; --page: #f6f6f9; --sheet: #fefefe; --head: #2d3047; --on: #f7f7fb; --amber: #ffb454; --pass: #1c6b46; --fail: #a92a20; --skip: #7a5200; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: var(--page); color: var(--ink); font: 1rem/1.55 system-ui, 'Segoe UI', Roboto, sans-serif; }
.wrap { width: min(960px, 100% - 40px); margin-inline: auto; }
header { padding-block: 32px; background: var(--head); color: var(--on); }
header .wrap { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: end; gap: 24px; }
h1 { font-size: 1.625rem; line-height: 1.3; }
h2 { margin-block: 40px 12px; font-size: 1.25rem; text-wrap: balance; }
.score { font-size: 3rem; font-weight: 700; line-height: 1; color: var(--amber); }
table { width: 100%; border-collapse: collapse; background: var(--sheet); }
th, td { padding: 12px 16px; border: 1px solid var(--line); text-align: start; vertical-align: top; }
thead th { background: var(--line); }
td p + p { margin-top: 6px; color: var(--soft); }
code { font: .9375em/1.5 ui-monospace, Consolas, monospace; overflow-wrap: anywhere; }
.state { font-weight: 700; }
.pass { color: var(--pass); }
.fail, .error { color: var(--fail); }
.skip { color: var(--skip); }
footer { padding-block: 32px 48px; color: var(--soft); font-size: .9375rem; }
a { color: inherit; }
@media (max-width: 620px) { th, td { padding: 10px; } .severity { display: none; } }
@media print { body, header { background: none; color: #000; } .score { color: #000; } tr { break-inside: avoid; } }
</style>
</head>
<body>
<header><div class="wrap">
  <div>
    <h1>Benchmark report</h1>
    <p>{{ profile }}, level {{ level }}, {{ timestamp }}</p>
    {%- if benchmark %}
    <p>Numbers and titles from the {{ benchmark }}</p>
    {%- endif %}
  </div>
  <p><span class="score">{{ compliance_score }}%</span> of the checks passed</p>
</div></header>
<main class="wrap">
  <h2>{{ total_checks }} check{{ '' if total_checks == 1 else 's' }}: {{ passed_checks }} passed, {{ failed_checks }} failed, {{ skipped_checks }} skipped{% if not_run %}, {{ not_run }} could not run{% endif %}</h2>
  <table>
    <thead><tr><th>No.</th><th>Check</th><th class="severity">Severity</th><th>Result</th></tr></thead>
    <tbody>
    {%- for check in results %}
    <tr>
      <td>{{ check.check_id }}</td>
      <td><p>{{ check.title }}</p><p>{{ check.description }}</p>{% if check.status == 'fail' and check.remediation %}<p>Fix: {% if check.remediation.startswith('sudo') %}<code>{{ check.remediation }}</code>{% else %}{{ check.remediation }}{% endif %}</p>{% endif %}</td>
      <td class="severity">{{ check.severity | capitalize }}</td>
      <td class="state {{ check.status }}">{{ words[check.status] or check.status }}</td>
    </tr>
    {%- endfor %}
    </tbody>
  </table>
</main>
<footer class="wrap"><p>A skipped check gives no verdict and does not count in the score.{% if not_run %} A check that could not run counts as not passed.{% endif %} Written by <a href="https://github.com/SiteQ8/CIS-Benchmark-Compliance-Checker">CIS Benchmark Compliance Checker</a>, which is not affiliated with the Center for Internet Security.</p></footer>
</body>
</html>
"""

WORDS = {"pass": "Passed", "fail": "Failed", "skip": "Skipped", "error": "Could not run"}


def system_name(profile: str) -> str:
    """ubuntu_24_04 is written as Ubuntu 24.04. A name you chose yourself stays as it is."""
    found = re.fullmatch(r"([a-z]+)_(\d+(?:_\d+)*)", profile)
    return f"{found[1].capitalize()} {found[2].replace('_', '.')}" if found else profile


class HTMLReporter:
    """Write the HTML report."""

    def __init__(self):
        self.template = Environment(autoescape=True).from_string(HTML_TEMPLATE)

    def generate(self, audit_data: Dict, output_path: str) -> str:
        """Write the report of one audit and return its path."""
        judged = [audit_data.get(key, 0) for key in ("passed", "failed", "skipped")]
        html_content = self.template.render(
            profile=system_name(audit_data.get("profile", "Unknown")),
            benchmark=audit_data.get("benchmark", ""),
            level=audit_data.get("level", 1),
            timestamp=(audit_data.get("timestamp") or datetime.now().isoformat())[:16].replace("T", " "),
            compliance_score=round(audit_data.get("compliance_score", 0)),
            total_checks=audit_data.get("total_checks", 0),
            passed_checks=audit_data.get("passed", 0),
            failed_checks=audit_data.get("failed", 0),
            skipped_checks=audit_data.get("skipped", 0),
            not_run=audit_data.get("total_checks", 0) - sum(judged),
            words=WORDS,
            results=audit_data.get("results", [])
        )

        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return output_path
