# ClinicLine

A beginner web security lab built around a fictional clinic company and its new patient portal.

> **Warning:** This application is vulnerable by design. Run it only on your own computer, never deploy it to a server, and never enter real personal information.

## Scenario

ClinicLine runs three clinics in the fictional town of Port Solmere. Its patient portal launched last week, and the company has hired you to assess it. You start with what any visitor has: the public site and the right to create an account.

Find out how far a patient can get.

## At a glance

| | |
| --- | --- |
| Difficulty | Beginner |
| Objectives | 3, designed to be solved in order |
| Points | 450, minus 10 for each hint you reveal |
| Tools | A browser with developer tools. An intercepting proxy such as Burp Suite Community or ZAP helps but is optional. |
| Background | Basic understanding of HTTP requests and JSON |

## Screenshots

| Landing page | Mission board |
| --- | --- |
| ![The ClinicLine landing page](docs/screenshots/home.png) | ![The mission board listing three objectives](docs/screenshots/mission-board.png) |

| Book a visit | My visits |
| --- | --- |
| ![The booking form](docs/screenshots/book.png) | ![A patient's list of visits](docs/screenshots/visits.png) |

## Requirements

- Windows or Linux (both verified by CI across Python 3.11, 3.12, and 3.13). macOS is not tested, though the lab is pure Python and likely to work.
- Python 3.11 or newer
- Internet access for the first start only, to download the Python packages

## Start the lab

**Windows**

```bat
lab.cmd start
```

In PowerShell, type `.\lab.cmd start`.

**Linux** (and other Unix-like systems)

```sh
sh lab.sh start
```

The first start creates a virtual environment inside this folder. Then open:

- Portal: <http://127.0.0.1:5080>
- Mission board: <http://127.0.0.1:5080/lab>

Press `Ctrl+C` to stop. If port 5080 is busy, add `--port 5081`.

## Reset the lab

```bat
lab.cmd reset
```

```sh
sh lab.sh reset
```

A reset clears accounts, bookings, and progress, and generates new flags. It works while the lab is running. Reset if the front desk schedule is empty, because visit dates are set at the last reset.

## Rules

1. Start from an account you register yourself.
2. Stay within the portal. The database file, the server process, and your operating system are out of scope.
3. Don't read the source code or the `clinicline/lab.py` hints until you finish. They contain spoilers.
4. No brute forcing or automated scanning is needed.

Flags look like `CLINICLINE{0123456789abcdef}` and are different on every installation. Submit them on the mission board.

## Hints

Each objective has three hints on the mission board, from a gentle nudge to a clear direction. Try for at least 15 minutes before you reveal one.

## Safety

- The server accepts connections from this computer only. The address is fixed in the code, with no option to change it.
- Requests with an unexpected `Host` header are rejected.
- Every person, clinic, and medical detail is invented.
- The pages load nothing from the internet.

## Run the tests

These checks confirm that the portal works normally. They contain no solutions.

On Windows, after the first start:

```bat
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

On Linux (and other Unix-like systems), use `.venv/bin/python` instead.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Python is not found | Install Python 3.11 or newer and make sure `python` (Windows) or `python3` works in your terminal. |
| The port is already in use | Start with another port, such as `lab.cmd start --port 5081`. |
| You were signed out | A reset removes all accounts. Register again. |

## Skills demonstrated (mild spoilers)

This section names the vulnerability classes the lab covers, so skip it until you have finished if you want no hints. It does not explain how to exploit anything.

ClinicLine is built entirely around **broken access control**, the category ranked first in the OWASP Top 10, shown here through three distinct weaknesses:

| Weakness | CWE | OWASP Top 10 | OWASP API Top 10 |
| --- | --- | --- | --- |
| Insecure direct object reference | [CWE-639](https://cwe.mitre.org/data/definitions/639.html) | A01:2021 Broken Access Control | API1:2023 Broken Object Level Authorization |
| Mass assignment | [CWE-915](https://cwe.mitre.org/data/definitions/915.html) | A01:2021 Broken Access Control | API3:2023 Broken Object Property Level Authorization |
| Missing function-level authorization | [CWE-862](https://cwe.mitre.org/data/definitions/862.html) | A01:2021 Broken Access Control | API5:2023 Broken Function Level Authorization |

The shared lesson: authentication proves who a user is, but every request still needs a server-side check of what that user is allowed to do.

## Sharing solutions

Please don't post flags or full solutions in public issues.

## License

Released under the [Apache License 2.0](../../LICENSE).
