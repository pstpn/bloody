# Plan

## v0 — done

One window, one shell, no daemon.

- [x] Window through `ui.Window` + `ui.Scene`, Menlo bound to four user face slots
- [x] Shell on a pty (`$SHELL`, `TERM=xterm-256color`, `COLORTERM=truecolor`), non-blocking reads
- [x] The pty descriptor registered with the window host, so the loop blocks instead of polling
- [x] Keys: named keys, Ctrl/Alt/Cmd chords, printable text
- [x] Mouse: wheel scrollback, left-drag selection, mouse reports when the app asks for them
- [x] Cmd+C / Cmd+V, bracketed paste through `vt`
- [x] Scrollback search: Cmd+F find bar, Enter / Cmd+G step matches, Cmd+V in the field, Esc closes
- [x] Tabs: Cmd+T, Cmd+W, Cmd+Shift+[ ], click to switch, per-tab pty and scrollback, cwd inherited when known
- [x] Quick-select hints: Cmd+Shift+H labels URLs and SHAs, letter copies to the clipboard
- [x] Commented default `~/.config/bloody/bloody.conf` written on first launch
- [x] Resize: grid, pty and metrics follow the window
- [x] Two palettes, blood and bone, applied through `vt.set_palette`
- [x] Real bold, italic and bold-italic faces; wide scalars pinned to the column grid
- [x] Cursor: shape from the config, blink, hollow while unfocused
- [x] Underline (single, double, curly, dotted, dashed, coloured), strike, reverse video, dim, background spans
- [x] Scrollbar thumb while the viewport is in the history
- [x] Title from the shell, replies to terminal queries
- [x] `~/.config/bloody/bloody.conf`
- [x] `--shot` and `--bench` dev modes
- [x] macOS navigation keys (Cmd/Option arrows and backspace, PageUp/PageDown scrollback, font zoom)
- [x] Double-click word and triple-click line selection
- [x] App icon in the bundle; DMG and zip release
- [x] `blood check`, `blood lint`, `blood test` clean; four unit tests

Budgets v0 was built against, all currently met:

| Budget | Target | Measured |
|---|---|---|
| binary | under 3 MB | 2.45 MB |
| memory at rest | under 160 MB | 150 MB |
| parse + grid | over 300 MB/s | 360 MB/s |
| start to first frame | under 300 ms | 222 ms (onscreen window) |

## v1 — next, in order

Each item is one small change to `main.blood` unless noted.

1. **Hyperlinks.** `RowSnapshot.links` is already in the snapshot; add hover and Cmd+click.
2. **IME preedit.** `EV_PREEDIT` / `EV_COMMIT` exist in the host; draw the composing string.
3. **Keybindings.** A `[keys]` section in the config, so copy, paste and scroll are rebindable.
4. **Splits.** `App` holds a list of tabs, so a split is two panes in one tab.
5. **Latency harness.** Inject a key, screenshot, diff: gives a real key-to-screen number to
   hold the frame policy against.

## Out of scope

- A multiplexer or remote sessions (they halve throughput, and `http`/`tls` would double the
  binary).
- `pkg/ui/terminal`: too much weight for what v0 does.
- Plugins, a command palette, an inspector, kitty graphics. bterm already has all of these; if
  they are wanted, use bterm.
- Windows and Linux. The host is Metal/AppKit; a Linux build would need a different host.

## Risks to watch

- `Scene.step_host_with` only lays out and encodes; a frame reaches the window only after `Window.present`. Skipping it left the real window black while `--shot` still rendered, because `--shot` presents offscreen.
- Parsing happens on the UI thread. It is fast (360 MB/s) and keeps the code single-threaded,
  but a pathological escape sequence storm will delay a frame. Move `feed` to a worker only if
  the latency harness shows it matters.
- The renderer paints one text run at a time, and pinned runs one scalar at a time. A line of
  dense CJK produces many paint calls; measure before adding a batching layer.
- `vt` and `ui` are pre-alpha. A toolchain bump can change signatures; CI pins 0.0.28.
- The curly underline is a 1 pt zigzag of rectangles, not a curve, so on a large font size it can read as stepped.
- Wide glyphs sit about 1 pt left of their two-cell centre; centring them means measuring every glyph every frame.
- The font family is bound once at start, and a family without real Bold/Italic faces falls back
  to the regular face with a weight trait, which the host may ignore.
