"""
Unit tests for the auditor and the command line.
"""

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from src.auditors import ubuntu_auditor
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
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    pages = [(ROOT / "docs" / name).read_text(encoding="utf-8") for name in ("index.html", "ar/index.html")]
    script = (ROOT / "scripts/bash/ubuntu_checks.sh").read_text(encoding="utf-8")
    for text in (readme, script, *pages):
        assert UbuntuAuditor.BENCHMARK in text
    assert dict(re.findall(r"^\| ([\d.]+) \| (.+?) \| \d \|", readme.replace("`", ""), re.M)) == checks
    for page in pages:
        assert re.findall(r'data-check="([\d.]+)"', page) == list(checks)
    data = json.loads((ROOT / "configs/cis_ubuntu_22_04.json").read_text(encoding="utf-8"))
    assert f"{data['profile_name']} v{data['benchmark_version']}" == UbuntuAuditor.BENCHMARK
    written = {c["id"]: c["title"] for c in data["checks"]}
    assert dict(re.findall(r"^# ([\d.]+) - (.+)$", script, re.M)) == written
    assert {n: t for n, t in written.items() if n in checks} == {n: t for n, t in checks.items() if n in written}


def test_the_page_prints_the_lines_of_the_report():
    """What the page says was found is what the tool wrote in the sample report."""
    report = (ROOT / "docs/sample-report.html").read_text(encoding="utf-8")
    for name in ("index.html", "ar/index.html"):
        lines = re.findall(r'<samp>([^<]+)</samp><b class="state', (ROOT / "docs" / name).read_text(encoding="utf-8"))
        assert len(lines) == 5 and all(f"<p>{line}</p>" in report for line in lines)


def test_ufw_is_asked_in_english(tmp_path, monkeypatch):
    """ufw is translated. On a German server it says "Status: Aktiv", which must not read as a firewall that is off."""
    ufw = tmp_path / "ufw"
    ufw.write_text('#!/bin/sh\nif [ "$LC_ALL" = C ]; then echo "Status: active"; else echo "Status: Aktiv"; fi\n')
    ufw.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}:/usr/bin:/bin")
    monkeypatch.setenv("LC_ALL", "de_DE.UTF-8")
    assert UbuntuAuditor().check_firewall_status().status == "pass"


def test_the_fix_for_the_firewall_keeps_ssh_open(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))
    result = UbuntuAuditor().check_firewall_status()
    assert (result.status, result.description) == ("fail", "ufw is not installed")
    assert result.remediation.index("ufw allow ssh") < result.remediation.index("ufw enable")


def test_auditd_is_its_program(tmp_path, monkeypatch):
    program = tmp_path / "auditd"
    monkeypatch.setattr(UbuntuAuditor, "AUDITD", (str(program),))
    assert UbuntuAuditor().check_audit_logging().status == "fail"
    program.write_text("")
    assert UbuntuAuditor().check_audit_logging().status == "pass"


@pytest.mark.parametrize("mode, uid, group, verdict", [
    (0o640, 0, "shadow", "pass"), (0o600, 0, "root", "pass"), (0o000, 0, "root", "pass"), (0o600, 0, "users", "pass"),
    (0o640, 0, "users", "fail"), (0o644, 0, "shadow", "fail"), (0o640, 1000, "shadow", "fail"),
])
def test_who_reads_the_hashes(monkeypatch, mode, uid, group, verdict):
    shadow, real = SimpleNamespace(st_mode=0o100000 | mode, st_uid=uid, st_gid=7), ubuntu_auditor.os.stat
    monkeypatch.setattr(ubuntu_auditor.os, "stat", lambda path, *a, **k: shadow if path == "/etc/shadow" else real(path, *a, **k))
    monkeypatch.setattr(ubuntu_auditor.grp, "getgrgid", lambda gid: SimpleNamespace(gr_name=group))
    assert UbuntuAuditor().check_file_permissions().status == verdict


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
