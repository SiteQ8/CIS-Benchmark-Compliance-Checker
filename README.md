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
sudo bash scripts/bash/ubuntu_checks.sh          # five checks for Ubuntu
.\scripts\powershell\windows_checks.ps1          # Windows Server: password history and firewall profiles
```

The first follows the same benchmark, with 1.1.1.1 for the cramfs kernel module in place of 2.1.22. The second takes 1.1.1, 9.1.1, 9.2.1 and 9.3.1 from the CIS Microsoft Windows Server 2022 Benchmark v5.1.0.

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
## The author and the book

<a href="https://cyberingulf.3li.info/"><img src="docs/about/books-en.webp" width="360" align="right" alt="The two books standing side by side, the English textbook in front and the Arabic reference behind it"></a>

CIS Benchmark Compliance Checker is by [Ali AlEnezi](https://3li.info), a senior security architect in Kuwait who leads security architecture at one of the largest financial institutions in the country and chairs cybersecurity risk committees in the financial sector in Kuwait and the Arabian Gulf.

Its information is used to update his textbook, [Cybersecurity in the Gulf](https://cyberingulf.3li.info/). An example goes from the tool into the book only after it has been run on a server, and it is run again whenever a recommendation changes its number or its value. It adds:

- A check that readers can run themselves to see what assurance means (chapter 5, Principles of Security Engineering and Risk)
- An example of a server that drifts from its secure settings, and how that is caught (chapter 20, Offensive Security and Assurance)

The [About page](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/about/) shows where each of these lands in the book.

<br clear="both">

<div dir="rtl">

## عن الأداة والكتاب

<a href="https://gulfcyber.3li.info/"><img src="docs/about/books-ar.webp" width="360" align="left" alt="الكتابان واقفان جنبا إلى جنب، المرجع العربي في الأمام والكتاب الإنجليزي خلفه"></a>

أمر صغير بلغة بايثون يفحص خمسة إعدادات في خادم Ubuntu وفق معيار CIS للتهيئة الآمنة ويكتب تقريرا بالنتيجة.

الأداة من إعداد [علي العنزي](https://3li.info)، وهو مهندس وقيادي في أمن المعلومات يقود هندسة الأمن في إحدى كبرى المؤسسات المالية في الكويت، ويرأس لجانا لمخاطر الأمن السيبراني في القطاع المالي في الكويت والخليج العربي.

تستخدم معلومات الأداة في تحديث كتابه [«المرجع الخليجي الشامل في الأمن السيبراني»](https://gulfcyber.3li.info/).

لا ينقل مثال من الأداة إلى الكتاب إلا بعد تشغيله على خادم، ويعاد التشغيل كلما تغير رقم بند أو قيمته في المعيار.

- أداة لتمرين التهيئة الآمنة في آخر الفصل، يجربها القارئ على خادم Ubuntu (الفصل 8، أمن الأنظمة ونقاط النهاية)
- مثال على خادم ابتعد عن إعداداته الآمنة وكيف يكشف ذلك (الفصل 8، أمن الأنظمة ونقاط النهاية)

في [صفحة عن الأداة](https://siteq8.github.io/CIS-Benchmark-Compliance-Checker/about/ar/) موضع كل إضافة من فصول الكتاب.

<br clear="both">

</div>
<!-- /about -->

## License

MIT. See [LICENSE](LICENSE).
