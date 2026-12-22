"""
Ubuntu Linux CIS Benchmark auditor.
"""

import grp
import os
import re
import stat
import subprocess

from .base_auditor import BaseAuditor, CheckResult


def max_days(login_defs: str):
    """The value of PASS_MAX_DAYS in the text of /etc/login.defs, or None when it is not set."""
    found = re.search(r'^\s*PASS_MAX_DAYS\s+(-?\d+)', login_defs, re.M)
    return int(found[1]) if found else None


def open_ports(table: str, state: str):
    """Ports of the sockets in that state, from the text of /proc/net/tcp and its like. Loopback is left out."""
    ports = set()
    for line in table.splitlines()[1:]:
        fields = line.split()
        address, port = fields[1].rsplit(':', 1)
        loopback = address == '0' * 24 + '01000000' or (
            address.endswith('7F') and (len(address) == 8 or address.startswith('0' * 16 + 'FFFF0000')))
        if fields[3] == state and not loopback:
            ports.add(int(port, 16))
    return ports


class UbuntuAuditor(BaseAuditor):
    """Ubuntu-specific CIS Benchmark auditor."""

    # the edition the numbers and titles below were read from
    BENCHMARK = "CIS Ubuntu Linux 22.04 LTS Benchmark v3.0.0"

    # number, title and severity of each check, in the order they run
    CHECKS = [
        ("5.4.1.1", "Ensure password expiration is configured", "high"),
        ("4.1.2", "Ensure ufw service is configured", "high"),
        ("6.2.1.1", "Ensure auditd packages are installed", "medium"),
        ("7.1.5", "Ensure access to /etc/shadow is configured", "high"),
        ("2.1.22", "Ensure only approved services are listening on a network interface", "medium"),
    ]

    AUDITD = ("/usr/sbin/auditd", "/sbin/auditd")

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
                            "Set PASS_MAX_DAYS to 365 or less in /etc/login.defs for new accounts, "
                            "and use chage for the existing ones")

    def check_firewall_status(self) -> CheckResult:
        """The ufw firewall is on."""
        # ufw answers in the language of the server, so it is asked in English
        try:
            result = subprocess.run(['ufw', 'status'], capture_output=True, text=True, env={**os.environ, 'LC_ALL': 'C'})
        except FileNotFoundError:
            return self._result("4.1.2", "fail", "ufw is not installed",
                                "sudo apt install ufw && sudo ufw allow ssh && sudo ufw enable")
        if 'need to be root' in result.stdout + result.stderr:
            return self._result("4.1.2", "error", "ufw answers only to root, so run the audit with sudo")
        active = 'Status: active' in result.stdout
        return self._result("4.1.2", "pass" if active else "fail", "ufw is active" if active else "ufw is not active",
                            "sudo ufw allow ssh && sudo ufw enable")

    def check_audit_logging(self) -> CheckResult:
        """auditd is installed. Its settings stay behind when the package is removed, so the program itself is looked for."""
        installed = any(os.path.exists(path) for path in self.AUDITD)
        return self._result("6.2.1.1", "pass" if installed else "fail",
                            "auditd is installed" if installed else "auditd is not installed", "sudo apt install auditd")

    def check_file_permissions(self) -> CheckResult:
        """The password hashes are out of reach."""
        try:
            info = os.stat('/etc/shadow')
        except OSError as e:
            return self._result("7.1.5", "error", f"/etc/shadow could not be examined: {e}")
        mode = stat.S_IMODE(info.st_mode)
        try:
            group = grp.getgrgid(info.st_gid).gr_name
        except KeyError:
            group = str(info.st_gid)
        # Ubuntu ships it as 640 for root and the shadow group, which its password helper needs, so 640 or stricter passes
        ok = info.st_uid == 0 and not mode & ~0o640 and (group in ("root", "shadow") or not mode & 0o070)
        return self._result("7.1.5", "pass" if ok else "fail",
                            f"The mode of /etc/shadow is {mode:03o}, {'root owns it' if info.st_uid == 0 else 'root does not own it'}"
                            f" and its group is {group}",
                            "sudo chown root:shadow /etc/shadow && sudo chmod 640 /etc/shadow")

    def check_service_configuration(self) -> CheckResult:
        """List the ports that are open to the network. Only you know which are approved, so the check gives no verdict."""
        found = []
        for name, state in (('TCP', '0A'), ('UDP', '07')):  # 0A is a TCP socket that listens, 07 a UDP socket that waits
            ports = set()
            for version in ('', '6'):
                try:
                    with open(f'/proc/net/{name.lower()}{version}', 'r') as f:
                        ports |= open_ports(f.read(), state)
                except OSError:
                    continue
            if ports:
                found.append(f"{name} {', '.join(map(str, sorted(ports)))}")
        return self._result("2.1.22", "skip", f"Open to the network: {' and '.join(found)}. "
                            "See the program behind each port: sudo ss -plntu" if found else "No port is open to the network")
