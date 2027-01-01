# Security Policy

## Supported versions

Only the latest release on `main` receives security fixes.

| Version | Supported |
| ------- | --------- |
| 0.1.x   | yes       |
| older   | no        |

## Reporting a vulnerability

Please do not report security issues in public issues or pull requests.

Use GitHub's private vulnerability reporting on this repository
("Security" -> "Report a vulnerability"), or email `s@pstnv.ru` with:

- a description of the issue and its impact
- steps to reproduce, or a proof-of-concept input
- affected commit or version

You can expect an acknowledgement within a few days. Once a fix is ready it
will be released and credited unless you prefer to stay anonymous.

## Scope

bloody runs a shell in a pty and parses untrusted terminal output. Issues in
its own code are in scope, for example:

- crashes or memory corruption from crafted escape sequences
- clipboard or paste handling that runs or leaks unintended data
- path or environment handling in the config file

Vulnerabilities in the Blood toolchain or the `vt`, `pty` and `ui` packages
should be reported to their respective maintainers as well.
