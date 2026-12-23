# <img src="docs/about/mark.svg" width="36" height="36" alt="" align="center"> CIS Benchmark Compliance Checker

<!-- film -->
![Ten seconds of the CIS Benchmark Compliance Checker: one command checks five settings of a new Ubuntu server and says what it found in each, and a second prints the fix for the three that failed](docs/flow.gif)

Checks five settings of an Ubuntu server with one command and prints the fix for each that fails.

**[How it works](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/)** | [بالعربية](#بالعربية)
<!-- /film -->

It is written in Python. It holds the five settings against the CIS Benchmark, scores them and writes a report in HTML, JSON or CSV, like [this one from a real run](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/sample-report.html). It changes nothing. Use it to see how a benchmark check works, and as a base for checks of your own.

## What it checks

| No. | Title in the benchmark | Level | How it decides |
|---|---|---|---|
| 5.4.1.1 | Ensure password expiration is configured | 1 | `PASS_MAX_DAYS` in `/etc/login.defs` is between 1 and 365 |
| 4.1.2 | Ensure ufw service is configured | 1 | `ufw status` answers that it is active |
| 6.2.1.1 | Ensure auditd packages are installed | 2 | the program `auditd` is there. Its settings stay behind when the package is removed, so they prove nothing |
| 7.1.5 | Ensure access to `/etc/shadow` is configured | 1 | root owns it, its group is `shadow` or root, and its mode is 640 or stricter |
| 2.1.22 | Ensure only approved services are listening on a network interface | 1 | lists the open ports and gives no verdict, so it is always skipped |

The numbers and titles are those of the CIS Ubuntu Linux 22.04 LTS Benchmark v3.0.0. The checks run on other versions of Ubuntu too. The benchmark for another version can number them differently, so match a check there by its title.

The score is the share of the checks that passed. Skipped checks are left out, and a check that could not run counts as not passed.

## Install

It needs Python 3.8 or later.

```bash
git clone https://github.com/SiteQ8/CIS-Benchmark-Compliance-Checker.git
cd CIS-Benchmark-Compliance-Checker
python3 -m venv .venv
.venv/bin/pip install .
```

## Use

Run it with `sudo`, because ufw answers only to root.

```bash
# run the checks and write ./reports/compliance_report.html and audit_results.json
sudo .venv/bin/cis-checker audit

# choose the formats and the folder
sudo .venv/bin/cis-checker audit --format html --format csv --output /var/reports

# print one fix for each failed check, for you to run
sudo .venv/bin/cis-checker remediate

# write a report again from earlier results
.venv/bin/cis-checker report --input reports/audit_results.json --format csv

# list the checks
.venv/bin/cis-checker list-items
```

Two scripts do without Python:

```bash
sudo bash scripts/bash/ubuntu_checks.sh    # Ubuntu
.\scripts\powershell\windows_checks.ps1    # Windows Server
```

The first makes five checks of the same benchmark, with 1.1.1.1 for the cramfs kernel module in place of 2.1.22. The second looks at the password history and the three firewall profiles. It takes 1.1.1, 9.1.1, 9.2.1 and 9.3.1 from the CIS Microsoft Windows Server 2022 Benchmark v5.1.0.

## Write your own check

A check is a method that returns a `CheckResult`. The [page of the tool](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/#own) has an example that runs as it is, and [examples/basic_audit.py](examples/basic_audit.py) shows the audit called from Python.

The files in `configs` describe the checks as data, for Ubuntu 22.04 and Windows Server 2022, each with the version of the benchmark its numbers come from. The command does not read them yet.

## Tests

```bash
pip install -r requirements-dev.txt
python3 -m pytest
```

## Limits

- It is not a full assessment. A benchmark has hundreds of recommendations and this tool looks at five.
- The Python command covers Ubuntu only.
- For the text of a benchmark, use the documents that [CIS](https://www.cisecurity.org/cis-benchmarks) publishes. This project is independent and not affiliated with CIS.
- Run it only on servers you are allowed to test, and try every fix on a test machine first.

<!-- about -->
## In my textbook

<a href="https://cyberingulf.3li.info/"><img src="docs/about/books-en.webp" width="280" align="right" alt="The two books standing side by side, the English textbook in front and the Arabic reference behind it"></a>

My textbook, [Cybersecurity in the Gulf](https://cyberingulf.3li.info/), gives this check to the reader in chapter 5, to see what assurance means. In chapter 20 it catches a server that has drifted from its secure settings.

CIS Benchmark Compliance Checker is the work of [Ali AlEnezi](https://3li.info), a senior security architect in Kuwait. [My other tools](https://github.3li.info/)

<br clear="both">

<div dir="rtl">

## بالعربية

<!-- film-ar -->
يفحص خمسة إعدادات في خادم Ubuntu بأمر واحد، ويكتب لك علاج ما لم ينجح منها.

**[شرحها](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/ar/)**
<!-- /film-ar -->

<a href="https://gulfcyber.3li.info/"><img src="docs/about/books-ar.webp" width="280" align="left" alt="الكتابان واقفان جنبا إلى جنب، المرجع العربي في الأمام والكتاب الإنجليزي خلفه"></a>

في الفصل الثامن من كتابي [«المرجع الخليجي الشامل في الأمن السيبراني»](https://gulfcyber.3li.info/) يجرب القارئ هذه الأداة بنفسه في تمرين التهيئة الآمنة، ثم يرى فيها كيف يكشف خادم ابتعد عن إعداداته.

&rlm;CIS Benchmark Compliance Checker من عمل [علي العنزي](https://3li.info)، وهو مهندس وقيادي في أمن المعلومات في الكويت، و[هذه بقية أدواتي](https://github.3li.info/ar/).

<br clear="both">

</div>
<!-- /about -->

## License

MIT. See [LICENSE](LICENSE).
