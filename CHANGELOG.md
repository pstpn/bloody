# Changelog

All notable changes to bloody are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-01-01

First public release.

### Added

- A native macOS terminal built on `vt`, `pty` and `ui` (Metal), in one file
  and with no network stack.
- Two themes: `blood` (dark) and `bone` (light), selected with `theme`.
- Real bold, italic and bold-italic faces, wide-glyph pinning, underline styles
  (single, double, curly, dotted, dashed), strike, reverse video and dim text.
- Cursor shapes (`block`, `bar`, `underline`), blink and a hollow unfocused
  cursor.
- Scrollback with a scrollbar thumb and mouse-wheel scrolling.
- Left-drag selection, Cmd+C / Cmd+V, bracketed paste and middle-click paste.
- Scrollback search on Cmd+F with match highlights, Enter / Cmd+G and
  Shift+Cmd+G stepping, Cmd+V in the find field and Esc to close.
- Tabs: Cmd+T, Cmd+W, Cmd+Shift+[ / ], click to switch, one pty per tab and
  working-directory inheritance when the shell reports it.
- Quick-select hints on Cmd+Shift+H: URLs and git SHAs are labelled, pressing
  the letter copies the target.
- macOS shortcuts: Cmd+Q, Cmd+A, Cmd+K; typing scrolls back to the bottom.
- `~/.config/bloody/bloody.conf`, written with commented defaults on first
  launch.
- `--shot` and `--bench` development modes.
- CI (check, lint, test) and a macOS bundle workflow that builds and ad-hoc
  signs `dist/bloody.app`.

[Unreleased]: https://github.com/pstpn/bloody/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/pstpn/bloody/releases/tag/v0.1.0
