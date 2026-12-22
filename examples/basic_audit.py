#!/usr/bin/env python3
"""
Run the audit from Python and print what failed.
"""

from cis_checker.auditors.ubuntu_auditor import UbuntuAuditor


def main():
    auditor = UbuntuAuditor(profile="ubuntu_22_04", level=1)

    for result in auditor.run_all_checks():
        print(f"{result.status:<6}{result.check_id:<9}{result.title}")
        if result.status == "fail":
            print(f"      {result.remediation}")

    print(f"\nScore: {auditor.get_compliance_score():.1f}%")
    auditor.export_results("audit_results.json")


if __name__ == "__main__":
    main()
