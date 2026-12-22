from setuptools import setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="cis-benchmark-checker",
    version="1.0.0",
    author="Ali AlEnezi",
    author_email="site@hotmail.com",
    description="Checks an Ubuntu server against a few recommendations of the CIS Benchmark",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/SiteQ8/CIS-Benchmark-Compliance-Checker",
    packages=["cis_checker", "cis_checker.auditors", "cis_checker.reports", "cis_checker.utils"],
    package_dir={"cis_checker": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: System Administrators",
        "Topic :: Security",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Operating System :: POSIX :: Linux",
    ],
    python_requires=">=3.8",
    install_requires=[
        "click>=8.0.0",
        "jinja2>=3.0.0",
        "distro>=1.7.0",
    ],
    entry_points={
        "console_scripts": [
            "cis-checker=cis_checker.cli:main",
        ],
    },
)
