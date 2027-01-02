# Contributing to bloody

Thanks for helping make bloody a better terminal. Bug reports, fixes and small,
focused features are all welcome.

## Reporting bugs

Open an issue with the bug report template. Include:

- macOS version and chip (Apple silicon or Intel)
- how you built or installed bloody (release build, `scripts/bundle.sh`, commit)
- what you did, what you expected, and what happened instead
- a screenshot or a `--shot` PNG if the problem is visual

For security issues, please do **not** open a public issue; see
[SECURITY.md](SECURITY.md).

## Building and checking

You need macOS and [Blood](https://github.com/anomalyco/blood) 0.0.28:

```sh
curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28
export PATH="$HOME/.blood/bin:$PATH"
blood check
blood lint
blood test
blood build bloody.main -o bloody --release --opt 3 --lto thin
```

To build the signed app bundle:

```sh
scripts/bundle.sh
```

To build the release archives (app, zip, dmg, sha256):

```sh
scripts/release.sh
```

CI runs `blood check`, `blood lint` and `blood test` on Linux. The macOS bundle
workflow is manual (`workflow_dispatch`); releases are cut locally with
`scripts/release.sh` and uploaded with `gh release create`.

## Design rules

bloody is deliberately small. Before sending a change, check that it fits:

- **One file, few dependencies.** The app lives in `main.blood` and depends on
  `vt`, `pty`, `ui` and `ui.tokens` only. New dependencies need a strong reason.
- **One thread, no timers.** The UI loop blocks in `ui.Window.poll` and wakes
  on the pty, input or resize. Keep it that way.
- **No network stack, no plugins, no image protocols.** See "Out of scope" in
  [docs/plan.md](docs/plan.md).
- **Measure, don't guess.** If a change affects throughput, size or memory,
  include the before/after numbers from `--bench` or `footprint`.
- **Keyboard input must stay usable on macOS.** Standard Cmd shortcuts should
  behave the way people expect from Terminal.app and iTerm2.

## Making a change

1. Fork the repository and create a branch.
2. Keep the change focused; update `README.md` or `docs/` when behaviour changes.
3. Run `blood check`, `blood lint` and `blood test`; all three must pass.
4. For visual changes, render a still with
   `./bloody --shot out.png [blood|bone|scrolled|unfocused|search|tabs|hints]`
   and attach it to the pull request.
5. Open a pull request using the template and describe what changed and why.

Commit messages in this repository use a short prefix: `[+]:` for additions and
`[*]:` for fixes, joined with ` + ` for several parts.

## Code of conduct

By participating you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

By contributing you agree that your contributions are licensed under the MIT
License, as described in [LICENSE](LICENSE).
