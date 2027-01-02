# Changelog

All notable changes to bloody are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.1] - 2027-01-02

### Fixed

- Shells spawned from a GUI launch now get a UTF-8 locale (`LANG`/`LC_CTYPE` default when unset),
  so Cyrillic and other non-ASCII input, zsh line editing and prompt redraws no longer break.

## [0.2.0] - 2027-01-02

### Added

- Cmd+click hyperlinks for `http://`, `https://` and `mailto:` URIs, with hover underline and
  pointer cursor.
- IME preedit: composing text is drawn at the cursor with the active clause underlined; commits
  are sent to the shell (or to the find field / hint picker when active).
- Configurable keybindings: `keys.copy`, `keys.paste`, `keys.find`, `keys.new-tab`,
  `keys.close-tab`, `keys.hints`, `keys.scroll-up`, `keys.scroll-down`.
- `--latency [rounds]` dev mode measuring key-to-frame latency (median ~3.7 ms on the build
  machine); `--shot link` and `--shot preedit` visual modes.

### Changed

- Draw hoists search-match and hint cursors outside the row loop (O(rows + matches) instead of
  O(rows × matches)) and skips taking a terminal snapshot on blink-only frames.

## [0.1.0] - 2027-01-02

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
- macOS shortcuts: Cmd+Q, Cmd+A, Cmd+K, Cmd+← / Cmd+→ / Cmd+⌫, Option+← / Option+→ /
  Option+⌫, Cmd+↑ / Cmd+↓, PageUp / PageDown scrollback, Cmd+= / Cmd+- / Cmd+0 font zoom;
  typing scrolls back to the bottom.
- Double-click word selection and triple-click line selection.
- App icon in the bundle (`bloody.icns`), packaged as a DMG and zip release.
- `scripts/bench.py` benchmark harness comparing throughput, launch, memory and size against
  Ghostty, Alacritty, kitty, WezTerm, Terminal.app and iTerm2.
- Batched pty reads and paced output frames so a 24 MB flood finishes at ~90 MB/s instead of
  crawling at ~1 MB/s; input frames bypass the pacing.
- `~/.config/bloody/bloody.conf`, written with commented defaults on first
  launch.
- `--shot` and `--bench` development modes.
- CI (check, lint, test) and a manual macOS bundle workflow that packages
  `dist/bloody.app` as zip and dmg.

[Unreleased]: https://github.com/pstpn/bloody/compare/v0.2.1...HEAD
[0.2.1]: https://github.com/pstpn/bloody/releases/tag/v0.2.1
[0.2.0]: https://github.com/pstpn/bloody/releases/tag/v0.2.0
[0.1.0]: https://github.com/pstpn/bloody/releases/tag/v0.1.0
