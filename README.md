# bloody

[![CI](https://github.com/pstpn/bloody/actions/workflows/ci.yml/badge.svg)](https://github.com/pstpn/bloody/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A small, fast terminal for macOS, written in [Blood](https://github.com/anomalyco/blood).

One window, tabs, no network stack. `vt` parses, `pty` spawns, `ui` draws with Metal. The
whole app is one file.

## Install

```sh
scripts/bundle.sh                 # builds and ad-hoc signs dist/bloody.app
rm -rf /Applications/bloody.app && cp -R dist/bloody.app /Applications
```

The bundle has to be signed after the binary is copied into it: the linker signature on the bare
executable is not a valid bundle signature, and Finder refuses to launch an unsigned bundle.
`scripts/bundle.sh` does this. A locally built app is not notarised, so if Gatekeeper ever
complains, right-click the app and choose Open.

Or run it straight from a build:

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood build bloody.main -o bloody --release --opt 3 --lto thin
./bloody
```

## Use

| Input | Action |
|---|---|
| typing, arrows, function keys, Ctrl/Alt chords | sent to the shell; typing scrolls back to the bottom |
| mouse wheel | scroll the scrollback |
| left drag | select text |
| window focus | the cursor turns hollow and stops blinking |
| Cmd+C | copy the selection |
| Cmd+V | paste |
| Cmd+Q | quit |
| Cmd+T | new tab |
| Cmd+W | close the tab; the window closes with the last tab |
| Cmd+Shift+[ / ] | previous / next tab; tabs are clickable too |
| Cmd+Shift+H | quick-select: label URLs and SHAs, press the letter to copy |
| Cmd+A | select the whole buffer |
| Cmd+K | clear the screen |
| Cmd+F | find in the scrollback: Enter or Cmd+G next match, Shift+Cmd+G previous, Esc closes |
| Cmd+V in the find field | paste into the query |
| middle click | paste |
| resize the window | the shell is resized with it |

The shell is `$SHELL`, or `/bin/zsh`. `TERM=xterm-256color`, `COLORTERM=truecolor`.

## Config

`~/.config/bloody/bloody.conf`, one `key = value` per line, `#` starts a comment. On first launch
the file is written with every key commented out at its default, so it is there to edit. Every
key is optional, and an unknown key or a bad value is ignored.

```ini
font = Menlo          # any installed monospace family
font-size = 13
padding-x = 18        # sets both axes; a later padding-y overrides the vertical one
padding-y = 18
cursor = block         # block | bar | underline
blink = true
scrollback = 10000     # lines
theme = blood          # blood (dark) | bone (light)
```

Dev modes:

```sh
bloody --shot out.png [scrolled|unfocused|blinkoff|search|tabs|hints]   # render a fixed screen offscreen, write a PNG
bloody --bench file [rounds]   # parser + grid throughput on a file of terminal output
```

## Measured on the build machine

macOS 27.0.1, Apple silicon, Blood 0.0.28, `blood build --release --opt 3 --lto thin`.

| | bloody |
|---|---|
| binary | 2.40 MB, single file |
| parser + grid throughput | 360 MB/s (24 MB of coloured output, one thread, no GPU) |
| memory at rest (`footprint`, shell idle) | 59 MB (peak 154 MB during startup) |
| start → window + first frame | 40–50 ms (`--shot`, headless) |

The throughput figure covers `vt` parse plus grid snapshot only, which is what
[vtebench](https://github.com/hallaji/terminal-benchmarks)-style harnesses measure; it excludes
GPU rasterisation. See [docs/analysis.md](docs/analysis.md) for how the other terminals were
measured and why the numbers are not strictly comparable.

## How it works

```
shell ──pty──▶ vt.Terminal.feed ──▶ vt.Snapshot ──▶ ui.Scene ──▶ Metal
                     ▲                  │
                     └── ui.Window.poll ┘   (blocks on the pty fd, no timers)
```

- The UI thread registers the pty descriptor with the window host (`ui.Window.watch_fd`) and
  blocks in `ui.Window.poll`. There are no threads, no mutexes and no timers: a wake-up is a
  readable pty, an input event or a resize.
- Output is drained into a 256 KiB buffer, fed to `vt` in one call, and drawn only when the
  grid is dirty.
- Painting is a flat list of `paint_rect` (backgrounds, selection, cursor, underlines) and
  `paint_text` (one call per styled run) on a single clipped root group. No per-cell nodes.
- Frame pacing follows the display: `scene.prefer(.Instant)`, one frame per wake-up.

## Layout

| Path | What |
|---|---|
| `main.blood` | the whole app: window, pty, input, renderer, `--shot`, `--bench` |
| `package.blood` | deps: `ui`, `vt`, `pty`, `ui.tokens` |
| `docs/analysis.md` | the analogues, the comparison, what bloody takes from each |
| `docs/plan.md` | what v0 has, what comes next, what stays out |
| `scripts/bundle.sh` | builds `dist/bloody.app` |
| `.github/workflows/ci.yml` | check, lint, test on every push |
| `.github/workflows/bundle.yml` | builds and signs `dist/bloody.app` on a tag or manually |
| `CONTRIBUTING.md` | how to build, test and send a change |
| `CHANGELOG.md` | release notes |
| `LICENSE` | MIT |

## Development

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood check && blood lint && blood test
blood build bloody.main -o bloody --release --opt 3 --lto thin
```

Blood 0.0.28 is pinned in CI: `curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28`.

## Contributing

Bug reports, fixes and focused features are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
Security issues should go through [SECURITY.md](SECURITY.md), not public issues.

## License

MIT. See [LICENSE](LICENSE).
