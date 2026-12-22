"""
Unit tests for the auditor and the command line.
"""

import json
import re
from pathlib import Path

import pytest
from click.testing import CliRunner

from src.auditors.base_auditor import CheckResult
from src.auditors.ubuntu_auditor import UbuntuAuditor, max_days, open_ports
from src.cli import main

ROOT = Path(__file__).resolve().parent.parent


def test_check_result_creation():
    result = CheckResult(check_id="1.1.1", title="Test check", status="pass", description="Test description", severity="high")

    assert result.check_id == "1.1.1"
    assert result.title == "Test check"
    assert result.status == "pass"
    assert result.severity == "high"


def test_check_result_to_dict():
    result_dict = CheckResult(check_id="1.1.1", title="Test check", status="pass").to_dict()
    assert isinstance(result_dict, dict)
    assert "check_id" in result_dict
    assert "timestamp" in result_dict


def test_ubuntu_auditor_creation():
    auditor = UbuntuAuditor("ubuntu_22_04", level=1)
    assert auditor.profile == "ubuntu_22_04"
    assert auditor.level == 1


def test_compliance_score_calculation():
    auditor = UbuntuAuditor("ubuntu_22_04")
    auditor.results = [
        CheckResult("1.1.1", "Test 1", "pass"),
        CheckResult("1.1.2", "Test 2", "pass"),
        CheckResult("1.1.3", "Test 3", "fail"),
        CheckResult("1.1.4", "Test 4", "fail"),
    ]
    assert auditor.get_compliance_score() == 50.0  # 2 passed out of 4

    # a skipped check gives no verdict, so it does not move the score
    auditor.results.append(CheckResult("1.1.5", "Test 5", "skip"))
    assert auditor.get_compliance_score() == 50.0


@pytest.mark.parametrize("text, days", [
    ("PASS_MAX_DAYS\t99999\n", 99999),
    ("# PASS_MAX_DAYS 30\nPASS_MAX_DAYS   365\n", 365),
    ("# PASS_MAX_DAYS 30\n", None),
])
def test_max_days(text, days):
    assert max_days(text) == days


def test_open_ports_leaves_loopback_and_other_states_out():
    table = """  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode
   0: 00000000:0016 00000000:0000 0A 00000000:00000000 00:00000000 00000000     0        0 1 1
   1: 0100007F:1F90 00000000:0000 0A 00000000:00000000 00:00000000 00000000     0        0 2 1
   2: 0500000A:C350 0600000A:01BB 01 00000000:00000000 00:00000000 00000000     0        0 3 1
"""
    assert open_ports(table, "0A") == {22}
    table6 = """  sl  local_address                         remote_address                        st tx_queue rx_queue
   0: 00000000000000000000000000000000:0050 00000000000000000000000000000000:0000 0A 00000000:00000000
   1: 00000000000000000000000001000000:0019 00000000000000000000000000000000:0000 0A 00000000:00000000
   2: 0000000000000000FFFF00000100007F:0CEA 00000000000000000000000000000000:0000 0A 00000000:00000000
"""
    assert open_ports(table6, "0A") == {80}


def test_numbers_are_the_same_everywhere():
    """The README, the page, the data file and the script write the numbers and titles of the tool."""
    checks = {number: title for number, title, _ in UbuntuAuditor.CHECKS}
    readme, page = (ROOT / "README.md").read_text(encoding="utf-8"), (ROOT / "docs/index.html").read_text(encoding="utf-8")
    script = (ROOT / "scripts/bash/ubuntu_checks.sh").read_text(encoding="utf-8")
    for text in (readme, page, script):
        assert UbuntuAuditor.BENCHMARK in text
    assert dict(re.findall(r"^\| ([\d.]+) \| (.+?) \| \d \|", readme.replace("`", ""), re.M)) == checks
    assert re.findall(r"<tr><td>([\d.]+)</td>", page) == list(checks)
    data = json.loads((ROOT / "configs/cis_ubuntu_22_04.json").read_text(encoding="utf-8"))
    assert f"{data['profile_name']} v{data['benchmark_version']}" == UbuntuAuditor.BENCHMARK
    written = {c["id"]: c["title"] for c in data["checks"]}
    assert dict(re.findall(r"^# ([\d.]+) - (.+)$", script, re.M)) == written
    assert {n: t for n, t in written.items() if n in checks} == {n: t for n, t in checks.items() if n in written}


def test_every_check_runs_and_is_listed():
    results = UbuntuAuditor().run_all_checks()
    assert [r.check_id for r in results] == [i for i, _, _ in UbuntuAuditor.CHECKS]
    assert {r.status for r in results} <= {"pass", "fail", "skip", "error"}
    assert all(r.remediation for r in results if r.status == "fail")


def test_audit_writes_its_reports(tmp_path):
    done = CliRunner().invoke(main, ["audit", "--output", str(tmp_path), "--format", "html", "--format", "csv"])
    assert done.exit_code == 0, done.output
    assert json.loads((tmp_path / "audit_results.json").read_text())["total_checks"] == 5
    assert "<table" in (tmp_path / "compliance_report.html").read_text()
    assert (tmp_path / "compliance_report.csv").read_text().startswith("Check ID")


if __name__ == "__main__":
    pytest.main([__file__])
