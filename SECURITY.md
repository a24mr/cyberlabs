# Security policy

## These labs are intentionally vulnerable

The applications in this repository contain deliberate security flaws for teaching purposes. The vulnerabilities are the product, not defects to report.

## Safe use

- Run labs only on a computer you control.
- Labs bind to `127.0.0.1` (localhost) and reject unexpected `Host` headers. Do not change this to expose a lab on a network.
- Do not deploy a lab to a shared, cloud, or public server.
- Use only invented data. Never enter real names, emails, passwords, or any personal information.
- Only test labs you are running yourself. Nothing here authorizes testing against any other system.

## Reporting a problem with the framework

Some issues are worth reporting because they affect safety or correctness rather than being part of the challenge:

- A lab binds to or is reachable on an address other than `127.0.0.1`.
- A lab reads, writes, or affects files outside its own folder.
- A flag or full solution is exposed in the public repository by mistake.
- An intended challenge cannot be solved, or a reset fails to restore the starting state.

Please open an issue for these. Describe the behaviour and how to reproduce it, but do not post a working exploit or a flag value in the clear. For anything you believe is sensitive, say so in the issue and ask for a private channel before sharing details.

## Supported versions

These are educational labs released as-is. The latest version on the default branch is the supported one.
