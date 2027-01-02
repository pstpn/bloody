<p align="center">
  <img src="assets/logo.png" alt="bloody logo" width="128" height="128">
</p>

<h1 align="center">bloody</h1>

<p align="center">
  <a href="https://github.com/pstpn/bloody/actions/workflows/ci.yml"><img src="https://github.com/pstpn/bloody/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/pstpn/bloody/releases"><img src="https://img.shields.io/github/v/release/pstpn/bloody?include_prereleases" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/platform-macOS-lightgrey.svg" alt="Platform: macOS">
  <img src="https://img.shields.io/badge/Blood-0.0.28-orange.svg" alt="Blood 0.0.28">
  <a href="https://github.com/pstpn/bloody/stargazers"><img src="https://img.shields.io/github/stars/pstpn/bloody?style=flat&logo=github" alt="GitHub stars"></a>
</p>

A small, fast terminal for macOS, written in [Blood](https://github.com/anomalyco/blood).

One window, tabs, no network stack. `vt` parses, `pty` spawns, `ui` draws with Metal. The
whole app is one file.

![bloody demo](assets/demo.gif)

## Features

| **Scrollback search** | **Quick-select hints** |
|:---:|:---:|
| ![scrollback search](assets/screen-search.png) | ![quick-select hints](assets/screen-hints.png) |
| Cmd+F, match highlights and a counter, Enter / Cmd+G and Shift+Cmd+G to step, Cmd+V in the field, Esc to close | Cmd+Shift+H labels URLs and git SHAs, press the letter to copy |
| **Tabs** | **Two themes** |
| ![tabs](assets/screen-tabs.png) | ![bone theme](assets/screen-bone.png) |
| Cmd+T, Cmd+W, Cmd+Shift+[ / ], click to switch; one pty and scrollback per tab | `blood` (dark) and `bone` (light), selected in the config file |

## Install

Download the latest `bloody-0.2.1-macos-arm64.dmg` (or the `.zip`) from
[Releases](https://github.com/pstpn/bloody/releases/latest), open it and drag `bloody.app` into
Applications. The release build is ad-hoc signed and not notarised yet, so on first launch
right-click the app and choose Open if Gatekeeper asks.

Build from source:

```sh
scripts/release.sh                # dist/bloody.app + zip + dmg + sha256
rm -rf /Applications/bloody.app && cp -R dist/bloody.app /Applications
```

The bundle has to be signed after the binary is copied into it: the linker signature on the bare
executable is not a valid bundle signature, and Finder refuses to launch an unsigned bundle.
`scripts/bundle.sh` does this (and ships the app icon). Or run it straight from a build:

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
| Cmd+← / Cmd+→ | beginning / end of the line |
| Cmd+⌫ | delete to the beginning of the line |
| Option+← / Option+→ / Option+⌫ | move / delete by word |
| Cmd+↑ / Cmd+↓ | scroll to the top / bottom of the scrollback |
| PageUp / PageDown | half-page scroll in the scrollback (sent to the app in the alternate screen) |
| Cmd+= / Cmd+- / Cmd+0 | bigger / smaller / reset the font size |
| double / triple click | select a word / a line |
| Cmd+F | find in the scrollback: Enter or Cmd+G next match, Shift+Cmd+G previous, Esc closes |
| Cmd+V in the find field | paste into the query |
| middle click | paste |
| Cmd+click on a link | open an http(s) or mailto link under the pointer |
| resize the window | the shell is resized with it |

The shell is `$SHELL`, or `/bin/zsh`. `TERM=xterm-256color`, `COLORTERM=truecolor`; `LANG` and
`LC_CTYPE` default to UTF-8 when unset so non-ASCII input and prompts work from a GUI launch.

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

# Keybindings: modifiers are cmd/super/meta, shift, alt/opt/option, ctrl/control;
# keys are a single character or enter, escape, tab, space, backspace, delete,
# up, down, left, right, home, end, pageup, pagedown.
# keys.copy = cmd+c
# keys.paste = cmd+v
# keys.find = cmd+f
# keys.new-tab = cmd+t
# keys.close-tab = cmd+w
# keys.hints = cmd+shift+h
# keys.scroll-up = pageup
# keys.scroll-down = pagedown
```

IME composition is supported: the preedit string is drawn at the cursor with the active clause
underlined and committed text is sent to the shell.

Dev modes:

```sh
bloody --shot out.png [scrolled|unfocused|blinkoff|search|tabs|hints|link|preedit]   # render a fixed screen offscreen, write a PNG
bloody --bench file [rounds]   # parser + grid throughput on a file of terminal output
bloody --latency [rounds]      # key-to-frame latency in a headless window with a real pty
```

## Benchmarks

Measured on this machine: macOS 27.0.1, Apple M3 Pro, default settings, the same 24 MB
ANSI-coloured file, median of 3–5 runs. Reproduce with `BENCH_FILE=... python3 scripts/bench.py`.

![benchmarks](assets/bench.png)

| Terminal | Output throughput | Launch to window | Memory at rest | App size |
|---|---:|---:|---:|---:|
| **bloody 0.2** | 85 MB/s | **232 ms** | 56 MB | **3.5 MB** |
| Ghostty 1.4.0 | **125 MB/s** | 377 ms | 163 MB | 69.0 MB |
| Alacritty 0.17.0 | 103 MB/s | 249 ms | 75 MB | 14.6 MB |
| kitty 0.51.1 | 87 MB/s | 393 ms | 180 MB | 387.9 MB |
| WezTerm 20240203 | 43 MB/s | 238 ms | 57 MB | 266.1 MB |
| Terminal.app | 20 MB/s | 370 ms | **42 MB** | 7.6 MB |
| iTerm2 3.7.2 | 10 MB/s | 764 ms | 234 MB | 199.7 MB |

- **Output throughput** — `cat` of a 24 MB ANSI-coloured file into the terminal, wall-clock
  until all bytes are consumed through the pty (backpressure included). End-to-end parser plus
  render loop; `bloody --bench` measures the bare `vt` parser at 360 MB/s.
- **Launch to window** — process spawn to first on-screen window (CoreGraphics window list poll
  every 1.5 ms), median of 3 runs; excludes shell prompt.
- **Memory at rest** — `footprint` `phys_footprint` of the main process with one idle shell after
  3.5 s.
- **App size** — total size of the `.app` bundle.

Runs were taken while the machine was busy (load average 4–10), so absolute numbers move with
load; the ratios hold.

## How it works

```
shell ──pty──▶ vt.Terminal.feed ──▶ vt.Snapshot ──▶ ui.Scene ──▶ Metal
                     ▲                  │
                     └── ui.Window.poll ┘   (blocks on the pty fd, no timers)
```

- The UI thread registers the pty descriptor with the window host (`ui.Window.watch_fd`) and
  blocks in `ui.Window.poll`. There are no threads, no mutexes and no timers: a wake-up is a
  readable pty, an input event or a resize.
- Output is drained into a 256 KiB buffer and fed to `vt` in batches; a flood retries the pty
  before yielding, and frames are coalesced to at most one per 16 ms while output is arriving.
  Typing, clicking and resizes bypass that pacing and paint on the next loop turn.
- Painting is a flat list of `paint_rect` (backgrounds, selection, cursor, underlines) and
  `paint_text` (one call per styled run) on a single clipped root group. No per-cell nodes.
- Idle frames are not drawn: `scene.prefer(.Instant)`, a frame only when the grid is dirty and
  the 16 ms pacing window has passed.

## Layout

| Path | What |
|---|---|
| `main.blood` | the whole app: window, pty, input, renderer, `--shot`, `--bench` |
| `package.blood` | deps: `ui`, `vt`, `pty`, `ui.tokens` |
| `scripts/bundle.sh` | builds `dist/bloody.app` with its icon |
| `scripts/release.sh` | builds the app, zip, dmg and sha256 for a release |
| `scripts/bench.py` | benchmark harness for the terminals in the table |
| `scripts/bench_chart.py` | renders `assets/bench.png` from the benchmark results |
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
