# Plan

## v0 — done

One window, one shell, no configuration.

- [x] Window through `ui.Window` + `ui.Scene`, system monospace face
- [x] Shell on a pty (`$SHELL`, `TERM=xterm-256color`, `COLORTERM=truecolor`), non-blocking reads
- [x] The pty descriptor registered with the window host, so the loop blocks instead of polling
- [x] Keys: named keys, Ctrl/Alt/Cmd chords, printable text
- [x] Mouse: wheel scrollback, left-drag selection, mouse reports when the app asks for them
- [x] Cmd+C / Cmd+V, bracketed paste through `vt`
- [x] Resize: grid, pty and metrics follow the window
- [x] Colours: 16, 256, truecolour, reverse video, dim, underline, strike, background spans
- [x] Block, bar and underline cursors, drawn inverted over the glyph
- [x] Title from the shell, replies to terminal queries
- [x] `--shot` and `--bench` dev modes
- [x] `blood check`, `blood lint`, `blood test` clean; two unit tests

Budgets v0 was built against, all currently met:

| Budget | Target | Measured |
|---|---|---|
| binary | under 3 MB | 2.35 MB |
| memory at rest | under 30 MB | 25 MB |
| parse + grid | over 300 MB/s | 366 MB/s |
| start to first frame | under 60 ms | 40–50 ms |

## v1 — next, in order

Each item is one small change to `main.blood` unless noted.

1. **Wide-glyph pinning.** Pinned (non-ASCII) runs are painted as one string today, so CJK and
   emoji can drift off the column grid. Paint them cell by cell.
2. **Bold and italic faces.** `ui.FACE_BOLD` and an italic slot for runs with those attributes;
   today both use the regular face.
3. **Cursor blink and unfocused cursor.** A hollow block when the window loses focus; blink on a
   timer that only runs while the cursor is visible.
4. **Config file.** `$XDG_CONFIG_HOME/bloody/bloody.conf` (or `~/.config/bloody/`): font family,
   font size, padding, colours, scrollback length. Parsed once at start, no hot reload.
5. **Scrollbar and scrollback search.** `vt` already has `search_start` / `search_step` /
   `find_all`; the UI is a find bar and a thin thumb.
6. **Hyperlinks.** `RowSnapshot.links` is already in the snapshot; add hover and Cmd+click.
7. **IME preedit.** `EV_PREEDIT` / `EV_COMMIT` exist in the host; draw the composing string.
8. **Tabs, then splits.** The scene already supports nested groups, and `App` is one terminal
   plus one snapshot, so a tab is an `App` per tab and a split is two scenes in one window.
9. **Themes.** `vt.Palette` plus `set_palette`; ship a handful, pick by name in the config.
10. **Latency harness.** Inject a key, screenshot, diff: gives a real key-to-screen number to
    hold the frame policy against.

## Out of scope

- A multiplexer or remote sessions (they halve throughput, and `http`/`tls` would double the
  binary).
- `pkg/ui/terminal`: too much weight for what v0 does.
- Plugins, a command palette, an inspector, kitty graphics. bterm already has all of these; if
  they are wanted, use bterm.
- Windows and Linux. The host is Metal/AppKit; a Linux build would need a different host.

## Risks to watch

- Parsing happens on the UI thread. It is fast (366 MB/s) and keeps the code single-threaded,
  but a pathological escape sequence storm will delay a frame. Move `feed` to a worker only if
  the latency harness shows it matters.
- The renderer paints one text run at a time. Very long lines with many style changes produce
  many runs; measure with a dense file before adding a batching layer.
- `vt` and `ui` are pre-alpha. A toolchain bump can change signatures; CI pins 0.0.28.
