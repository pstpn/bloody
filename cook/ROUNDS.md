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

Stills: `cook/stills/r01/blood.png`, `bone.png`, `scrolled.png`, `unfocused.png`. All four
inspected: colours, faces, wide glyphs, padding, the bar cursor, the hollow cursor and the
scrollbar thumb are as specified. `--shot` grew an optional mode argument so the scrolled and
unfocused states can be rendered without a display.

Decisions:
- PostScript names over family+weight: `sh.font` ignores the weight on the PostScript path, and
  `"SF Mono"` does not resolve at all on this machine.
- Blink is driven by the existing 100 ms idle poll, so it costs no extra timer.
- The config parser is line-based with `??` fallbacks; no schema, no hot reload.

Open for round 2:
- Bright ANSI slots on the bone theme are close to the normal slots in lightness.
- The scrollbar thumb sits lower than the offset suggests; check the mapping against
  `viewport_offset` and `scrollback_len` on a real scroll.

## Round 2 — critic findings fixed

Critic on round 1 (fresh context, four stills): palette 3, type 4, layout 4, detail 4, restraint 3.
Verdict: type is finished, the rest is not. The brief's "one saturated element" was false: the
cursor red equalled the palette red and the scrollbar thumb was a second red.

Fixed:
- Underline was never drawn: it lives in `Style.underline()` and `Style.underline_color()`, not in
  the `ATTR_UNDERLINE` bit. Now drawn from those, with a second line for `.Double`.
- ANSI reds moved off the cursor (dark 1 `#C0654F`, 9 `#E8887A`; bone 1 `#A8452A`, 9 `#8F4A32`),
  so the cursor is the only arterial red on screen.
- Bone palette rewritten for contrast on `#EFE7E0`: bright slots are darker and more saturated,
  dim blends 0.35 instead of 0.5.
- Scrollbar thumb is neutral (`#4A4345` dark, `#B8ABA5` light) with a 2 pt radius.
- Row pitch snapped to whole device pixels, so identical rows rasterise the same.
- Hollow cursor stroke 1.5 -> 1.0 pt.
- The `--shot` sample now shows all 16 colours, chips with one blank cell of padding, a light
  truecolour foreground on the dark chips, a prompt line and a `blinkoff` mode.

Stills: `cook/stills/r02/{blood,bone,scrolled,unfocused,blinkoff}.png`. Inspected: underline,
cursor states, thumb, chips and contrast are as specified in both themes.

Decisions:
- On a light surface "bright" cannot mean lighter; the bone theme encodes it as darker, and
  normal/bright pairs are allowed to sit close together.
- The dark chips in the sample use an explicit truecolour foreground instead of ANSI 15, because
  slot 15 is near-black in the bone theme.

Open for round 3:
- Wide glyphs sit about 1 pt left of their two-cell centre.
- The scrollbar thumb position has not been checked against `viewport_offset` on a real scroll.
- Curly, dotted and dashed underlines are drawn as a single line.

## Round 3 — light palette, black, underline position

Critic on round 2 (fresh context, five stills): palette 4 (bone), type 7, layout 5, detail 6,
restraint 5. Verdict: the dark theme is finished work, the light theme is a first draft.

Fixed:
- Bone bright set was the same colour as the normal set (green pair ΔE 2.4, yellow 3.9). Replaced
  with a real step down in lightness: 9 `#7A2A14`, 10 `#27501A`, 11 `#5C3A00`, 12 `#16355E`,
  13 `#4A1838`, 14 `#14423C`, 15 `#3E3133`.
- Dark `black` was a hole (1.09:1) and `b.black` a smear (2.38:1): now `#3A2C2F` and `#6E6263`.
- Underline sat on the cell floor, 6 px under the baseline: moved to `ch - 3.0`.
- xterm 236 was the only neutral grey on screen: tinted to `#332D2E` through a palette override.
- Sample line: the unreadable `black` chip is gone, the saturated red chip is one word, and the
  dark chips use the bone surface colour as their foreground instead of the dark theme's.

Checked, not a bug: the scrollbar thumb. The sample feeds 209 lines into a 30-row grid, so
`scrollback_len` is 179 and the track is 1104 device px: thumb 1104 x 30 / 209 = 158 px, and at
offset 40 of 179 its top is 763 px. Both match the still.

Accepted: the row pitch ratio is 1.385 at 13 pt and 1.357 at 14 pt, because the pitch snaps to
whole device pixels. Deriving it from the font size instead would drop the per-family metrics.

Open for round 4:
- Wide glyphs sit about 1 pt left of their two-cell centre.
- Curly, dotted and dashed underlines are drawn as a single line.

## Round 4 — one saturated element, monotonic greys, symmetric padding

Critic on round 3 (fresh context, five stills): palette 3 (bone), type 7, layout 4, detail 6,
restraint 2 (bone). Verdict: the dark theme is coherent, the light theme still loses the
saturation contest to its own demo text.

Fixed:
- The sample's `white` swatch had a hard-coded foreground, so on bone it was pixel-identical to
  the `reverse` swatch and on blood it injected a colour from the other theme. The swatch is gone;
  the ANSI row above already prints `white`.
- The sample's `vt` token was xterm 39 (`#00AFFF`, 2.00:1 on bone, the most chromatic thing in
  the frame) and its `truecolour` word was the cursor colour itself. Now bright blue and a muted
  `#9A6B4F`, so the cursor is the only saturated element in both themes.
- Greys made monotonic and none equal to the foreground. Dark: 0 `#5A4A4E`, 8 `#7E7574`,
  7 `#C9BFB9`. Bone: 0 `#2E2225`, 8 `#5E5355`, 7 `#7E7574`, 15 `#928C89`.
- Bone ANSI red pulled to `#964B36`, 28.9 ΔE from the cursor.
- Default `padding-y` is now 18 pt, equal to `padding-x`.

Checked again, not a bug: the scrollbar thumb. The code computes
`top = pad + track * (scrollback_len - viewport_offset) / (scrollback_len + rows)`, which is the
proportional mapping; with 179 scrollback rows, 30 visible and offset 40 it predicts a 158 px
thumb at 763 px, and the still measures 158 px at 761 px. The critic's 13.8% figure divides by
the full window height instead of the padded track.

Open for round 5:
- Wide glyphs sit about 1 pt left of their two-cell centre.
- Curly, dotted and dashed underlines are drawn as a single line.
- Bone `b.white` is 2.71:1, usable as a background only.
