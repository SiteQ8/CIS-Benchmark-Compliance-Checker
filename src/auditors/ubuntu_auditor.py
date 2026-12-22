"""
Ubuntu Linux CIS Benchmark auditor.
"""

import os
import re
import stat
import subprocess

from .base_auditor import BaseAuditor, CheckResult


def max_days(login_defs: str):
    """The value of PASS_MAX_DAYS in the text of /etc/login.defs, or None when it is not set."""
    found = re.search(r'^\s*PASS_MAX_DAYS\s+(-?\d+)', login_defs, re.M)
    return int(found[1]) if found else None


class UbuntuAuditor(BaseAuditor):
    """Ubuntu-specific CIS Benchmark auditor."""

    # number, title and severity of each check, in the order they run
    CHECKS = [
        ("5.4.1.1", "Ensure password expiration is 365 days or less", "high"),
        ("3.5.1.1", "Ensure ufw is installed and enabled", "high"),
        ("4.1.1.1", "Ensure auditd is installed", "medium"),
        ("6.1.2", "Ensure permissions on /etc/shadow are configured", "high"),
        ("2.1.1", "Ensure unnecessary services are not running", "medium"),
    ]

    def __init__(self, profile: str = "ubuntu_22_04", level: int = 1):
        super().__init__(profile, level)
        self.os_name = "Ubuntu"

    def _result(self, check_id: str, status: str, description: str, remediation: str = "") -> CheckResult:
        title, severity = next((t, s) for i, t, s in self.CHECKS if i == check_id)
        return CheckResult(check_id=check_id, title=title, status=status, description=description,
                           remediation=remediation if status == "fail" else "", severity=severity)

    def check_password_policy(self) -> CheckResult:
        """New accounts must change their password within a year."""
        try:
            with open('/etc/login.defs', 'r') as f:
                days = max_days(f.read())
        except OSError as e:
            return self._result("5.4.1.1", "error", f"/etc/login.defs could not be read: {e}")
        ok = days is not None and 0 < days <= 365
        return self._result("5.4.1.1", "pass" if ok else "fail",
                            "PASS_MAX_DAYS is not set" if days is None else f"PASS_MAX_DAYS is {days}",
                            "Set PASS_MAX_DAYS to 365 or less in /etc/login.defs. It applies to new accounts, "
                            "use chage for the existing ones")

    def check_firewall_status(self) -> CheckResult:
        """The ufw firewall is on."""
        try:
            result = subprocess.run(['ufw', 'status'], capture_output=True, text=True)
        except FileNotFoundError:
            return self._result("3.5.1.1", "fail", "ufw is not installed", "Run: sudo apt install ufw && sudo ufw enable")
        if 'need to be root' in result.stdout + result.stderr:
            return self._result("3.5.1.1", "error", "ufw answers only to root, so run the audit with sudo")
        active = 'Status: active' in result.stdout
        return self._result("3.5.1.1", "pass" if active else "fail", "ufw is active" if active else "ufw is not active",
                            "Run: sudo ufw enable (allow SSH first when you are connected over it)")

    def check_audit_logging(self) -> CheckResult:
        """auditd is installed."""
        installed = os.path.exists('/etc/audit/auditd.conf')
        return self._result("4.1.1.1", "pass" if installed else "fail",
                            "auditd is installed" if installed else "auditd is not installed", "Run: sudo apt install auditd")

    def check_file_permissions(self) -> CheckResult:
        """The password hashes are out of reach."""
        try:
            mode = stat.S_IMODE(os.stat('/etc/shadow').st_mode)
        except OSError as e:
            return self._result("6.1.2", "error", f"/etc/shadow could not be examined: {e}")
        # Ubuntu ships it as 640 for root and the shadow group, which its password helper needs, so 640 or stricter passes
        return self._result("6.1.2", "fail" if mode & ~0o640 else "pass", f"The mode of /etc/shadow is {mode:03o}",
                            "Run: sudo chown root:shadow /etc/shadow && sudo chmod 640 /etc/shadow")

    def check_service_configuration(self) -> CheckResult:
        """Count the running services. There is no baseline to compare them with yet, so the check gives no verdict."""
        try:
            result = subprocess.run(['systemctl', 'list-units', '--type=service', '--state=running', '--no-legend'],
                                    capture_output=True, text=True)
            found = f"{len(result.stdout.splitlines())} services are running"
        except OSError as e:
            found = f"The services could not be listed: {e}"
        return self._result("2.1.1", "skip",
                            f"{found}. Review them by hand: systemctl list-units --type=service --state=running")
