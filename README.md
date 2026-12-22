<!-- logo -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/about/logo-dark.svg">
    <img src="docs/about/logo.svg" height="84" alt="CIS Benchmark Compliance Checker">
  </picture>
</p>
<!-- /logo -->

# CIS Benchmark Compliance Checker

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.8 or later](https://img.shields.io/badge/python-3.8%2B-blue.svg)

A small Python command that checks five settings of an Ubuntu server against the CIS Benchmark, scores them and writes a report in HTML, JSON or CSV. It reads the settings and changes nothing. Use it to see how a benchmark check works, and as a base for checks of your own.

![The page of the tool, with the output of an audit on an Ubuntu container](docs/about/shot-en.webp)

A [report from a real run](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/sample-report.html) is on the [page of the tool](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/).

## What it checks

| No. | Check | How it decides |
|---|---|---|
| 5.4.1.1 | Password expiration is 365 days or less | `PASS_MAX_DAYS` in `/etc/login.defs` is between 1 and 365 |
| 3.5.1.1 | ufw is installed and enabled | `ufw status` answers that it is active |
| 4.1.1.1 | auditd is installed | its configuration file exists |
| 6.1.2 | Permissions on `/etc/shadow` | mode 640 or stricter |
| 2.1.1 | Services | counts what is running and gives no verdict, so it is always skipped |

The numbers are the ones in the tool's own profile. They move from one version of the benchmark to the next, so match a check by its title.

The score is the share of the checks that passed. Skipped checks are left out, and a check that could not run counts as not passed.

## Install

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

# print one fix for each failed check, you run them yourself
sudo .venv/bin/cis-checker remediate

# write a report again from earlier results
.venv/bin/cis-checker report --input reports/audit_results.json --format csv

# list the checks
.venv/bin/cis-checker list-items
```

Two scripts do without Python:

```bash
sudo bash scripts/bash/ubuntu_checks.sh          # five checks for Ubuntu
.\scripts\powershell\windows_checks.ps1          # Windows Server: password history and firewall profiles
```

## Write your own check

A check is a method that returns a `CheckResult`. The [page of the tool](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/#own) has an example that runs as it is, and [examples/basic_audit.py](examples/basic_audit.py) shows the audit called from Python.

The files in `configs` describe the checks as data, for Ubuntu 22.04 and Windows Server 2022. The command does not read them yet.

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
## The author and the book

<a href="https://cyberingulf.3li.info/"><img src="docs/about/books-en.webp" width="360" align="right" alt="The two books standing side by side, the English textbook in front and the Arabic reference behind it"></a>

CIS Benchmark Compliance Checker is by [Ali AlEnezi](https://3li.info), a senior security architect in Kuwait who leads security architecture at one of the largest financial institutions in the country and chairs cybersecurity risk committees in the financial sector in Kuwait and the Arabian Gulf.

Its information is used to update his textbook, [Cybersecurity in the Gulf](https://cyberingulf.3li.info/). When a recommendation changes its number or its value, the check is corrected and run on a server first, and the book takes the tested example. It adds:

- A check that readers can run themselves to see what assurance means (chapter 5, Principles of Security Engineering and Risk)
- An example of a server that drifts from its secure settings, and how that is caught (chapter 20, Offensive Security and Assurance)

The [About page](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/about/) shows where each of these lands in the book.

<br clear="both">

<div dir="rtl">

## عن الأداة والكتاب

<a href="https://gulfcyber.3li.info/"><img src="docs/about/books-ar.webp" width="360" align="left" alt="الكتابان واقفان جنبا إلى جنب، المرجع العربي في الأمام والكتاب الإنجليزي خلفه"></a>

أمر صغير بلغة بايثون يفحص خمسة إعدادات في خادم Ubuntu وفق معيار CIS للتهيئة الآمنة ويكتب تقريرا بالنتيجة.

أعدها [علي العنزي](https://3li.info)، وهو مهندس وقيادي في أمن المعلومات يقود هندسة الأمن في إحدى كبرى المؤسسات المالية في الكويت، ويرأس لجانا لمخاطر الأمن السيبراني في القطاع المالي في الكويت والخليج العربي.

تستخدم معلومات الأداة في تحديث كتابه [«المرجع الخليجي الشامل في الأمن السيبراني»](https://gulfcyber.3li.info/).

حين يتغير رقم بند أو قيمته في المعيار يعدل الفحص أولا ويجرب على خادم، ثم ينقل المثال المجرب إلى الكتاب.

- أداة لتمرين التهيئة الآمنة في آخر الفصل، يجربها القارئ على خادم Ubuntu (الفصل 8، أمن الأنظمة ونقاط النهاية)
- مثال على خادم ابتعد عن إعداداته الآمنة وكيف يكشف ذلك (الفصل 8، أمن الأنظمة ونقاط النهاية)

في [صفحة عن الأداة](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/about/ar/) موضع كل إضافة من فصول الكتاب.

<br clear="both">

</div>
<!-- /about -->

## License

MIT. See [LICENSE](LICENSE).
