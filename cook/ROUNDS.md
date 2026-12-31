# Rounds

## Round 1 — design tokens, real faces, config, cursor states

Focus: the first design pass plus the v1 items that change how the terminal looks.

Done:
- Oxblood and bone palettes, applied through `vt.Terminal.set_palette`; window chrome follows
  `ui.tokens.Theme.Dark` / `.Light`.
- Menlo bound to user face slots 16–19 by PostScript name, with a family+weight fallback, so
  bold, italic and bold-italic are real faces.
- Padding 18/14 pt, line height `line_h() * 1.18`, Menlo 13 pt, all configurable.
- Cursor: shape from the config unless the app asked for one, blink at 530 ms that resets on
  output and typing, hollow block while the window is unfocused.
- Wide scalars painted per cell with `ui.tokens.scalar_width`, so CJK sits on the grid.
- Scrollbar thumb in the accent colour, only while the viewport is in the history.
- Selection drawn in the accent colour at 0.38 alpha instead of a fixed blue.
- `~/.config/bloody/bloody.conf`: `font`, `font-size`, `padding-x`, `padding-y`, `cursor`,
  `blink`, `scrollback`, `theme`. Unknown keys and bad values are ignored.
- `--shot` honours the config, so a fake `HOME` renders any theme.

Measured: 360 MB/s parse+grid, 2.37 MB binary, `blood check` and `blood lint` clean, 3 tests pass.

Stills: `cook/stills/r01/blood.png`, `cook/stills/r01/bone.png`. Both inspected: colours, faces,
wide glyphs, cursor and padding are as specified.

Decisions:
- PostScript names over family+weight: `sh.font` ignores the weight on the PostScript path, and
  `"SF Mono"` does not resolve at all on this machine.
- Blink is driven by the existing 100 ms idle poll, so it costs no extra timer.
- The config parser is line-based with `??` fallbacks; no schema, no hot reload.

Open for round 2:
- Bright ANSI slots on the bone theme are close to the normal slots in lightness.
- Nothing verifies the unfocused hollow cursor or the scrollbar in a still yet.
