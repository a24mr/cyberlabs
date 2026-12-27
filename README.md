# CyberLabs

[![tests](https://github.com/a24mr/cyberlabs/actions/workflows/tests.yml/badge.svg)](https://github.com/a24mr/cyberlabs/actions/workflows/tests.yml)

Original, intentionally vulnerable training labs for hands-on web and application security practice. Every lab is a believable, self-contained application that runs on your own machine, with a mission board, flags, and graded hints.

Built as open educational resources for people learning penetration testing.

> **Safety first.** Every lab here is deliberately insecure. Run labs only on your own computer, bound to `127.0.0.1`. Never deploy them to a shared or public server, and never enter real personal data.

## Labs

| Lab | Focus | Difficulty | Status |
| --- | --- | --- | --- |
| [ClinicLine](labs/clinicline) | Broken access control in a patient portal | Beginner | Available |
| ParcelTrail | Injection and credential handling | Beginner to intermediate | Planned |
| InkDepot | SSRF to server-side template injection | Intermediate | Planned |

More labs are on the way across web, API, Linux, Windows, network, and Active Directory topics.

## How the labs work

- Each lab is a complete application with a realistic scenario and a fictional company.
- A built-in **mission board** lists the objectives and accepts flags.
- **Flags are generated on each installation**, so they are never stored in this repository and cannot be copied between players.
- Each objective offers graded hints, from a gentle nudge to a clear direction.
- A one-command **reset** restores the lab to its starting state.

## Getting started

Each lab has its own README with full instructions. In short:

```sh
cd labs/clinicline
# Windows
lab.cmd start
# Linux or macOS
sh lab.sh start
```

The first start creates an isolated virtual environment inside the lab folder. You need Python 3.11 or newer.

Tested on Windows and Linux with Python 3.11, 3.12, and 3.13 (see CI). macOS is not tested yet.

## Repository layout

```
labs/        Public lab source. One folder per lab.
.github/     Continuous integration that runs each lab's tests.
```

Solutions, write-ups, and spoilers are kept in a separate private location and are never published here.

## For learners

Try each objective for a while before revealing a hint. Please don't post flags or full solutions in public issues, so others can enjoy the challenge.

## Contributing and feedback

Issues and suggestions are welcome. Found an unintended shortcut or a bug? Open an issue describing the behaviour, without posting a working exploit or flag in the clear.

## Security

See [SECURITY.md](SECURITY.md) for how these labs are kept safe to run and how to report a problem.

## License

Released under the [Apache License 2.0](LICENSE).
