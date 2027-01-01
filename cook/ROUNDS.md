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

## Round 5 — one red on screen, legible greys, exact grid

Critic on round 4 (fresh context, five stills): palette 4 (bone), type 7, layout 5 (bone),
detail 7, restraint 3 (bone). Verdict: it holds up as a deliberately designed terminal, but its
own test content and the light theme's greys undermine it. The single change that would help
most: delete the filled red swatch and re-derive the ANSI reds from the cursor's hue.

Fixed:
- ANSI reds re-derived from the cursor hue, lower saturation and value only: dark 1 `#A8443B`,
  9 `#C46A60`; bone 1 `#8E3A30`, 9 `#A8493C`. The cursor stays the only 80 %-saturated red.
- Grey ladders rebuilt as monotonic contrast ladders: dark 0 `#6B5F61`, 8 `#8C8382`; bone 0
  `#241A1C`, 8 `#4A4244`, 7 `#6E6664`, 15 `#8A8280`.
- The filled red swatch is gone from the sample; the second truecolour token too.
- `padding-x` now sets both axes, so a config that sets only `padding-x` stays symmetric.
- The window is sized to the grid at startup, so no dead strip sits under the last row.
- Underline styles: single, double, curly, dotted, dashed, with `Style.underline_color()`.

Stills: `cook/stills/r05/{blood,bone,scrolled,unfocused,blinkoff}.png`. Inspected blood and bone:
one saturated element (the cursor), legible greys in both themes, symmetric padding, four
underline styles, no filled swatch.

Decisions:
- The critic's red pair inverts the round 3 rule for bone only (bright red is lighter than
  normal red there); accepted, because hue agreement with the cursor matters more than the rule.
- The window is snapped once at startup, not on every resize, so a user resize cannot fight it.
- Wide-glyph centring stays out: it needs a text measurement per glyph per frame.

Open for round 6:
- Wide glyphs sit about 1 pt left of their two-cell centre.
- The curly underline is a 1 pt zigzag, not a curve.
- Bone `b.white` is 3.1:1, usable as a background only.

## Round 6 — scrollback search

Focus: the first feature round. Search in the scrollback, since `vt` already has `find_all`.

Done:
- Cmd+F opens a find bar at the bottom: label, query, and a right-aligned counter (`n/m`, or
  `no matches`).
- Typing edits the query; matches are recomputed with `vt.Terminal.find_all` and the current
  match is revealed in the middle of the screen. Enter steps to the next match, Backspace edits,
  Esc closes. While the bar is open, keys go to it, not to the shell.
- Matches are painted with the neutral thumb colour (0.85 alpha for the current one, 0.42 for
  the rest), so the cursor stays the only saturated thing on screen.
- `--shot out.png search` renders the bar with the query `wide`.

Stills: `cook/stills/r06/{blood,bone,scrolled,unfocused,blinkoff,search}.png`. The search still
was inspected: bar, counter `1/1` and the highlight on `wide` are as specified.

Decisions:
- `find_all` on every keystroke instead of `search_start` / `search_step`: simpler, and the
  budget only matters on a scrollback far larger than the default 10 000 lines.
- The query lives in an owned local and is pushed into `App` with `.clone()`; reading the field
  and writing another field in the same step is refused by the borrow checker.

Open for round 7:
- The round 5 critic has not reported yet; its findings still have to be folded in.
- Wide glyphs ~1 pt left of centre, curly underline is a zigzag, bone `b.white` 3.1:1.
- Tabs, splits, hyperlinks, IME preedit, keybindings and a latency harness are not built.

## Round 7 — separable ramps, underlines off the baseline, cursor on the font box

Critic on round 5 (fresh context, five r05 stills): palette 4 (bone), type 5 (scrolled), layout 5
(scrolled), detail 4 (bone), restraint 4 (bone). Verdict: it reads as a designed terminal, but it
is not yet precise; the single most valuable change was to make all sixteen ANSI colours separable.

Fixed:
- Dark ramp rebuilt as a contrast ladder: 0 `#82797a`, 7 `#cfc5bf`, 8 `#b3aaa8`, 15 `#fbf6f1`,
  fg `#e2d8d1`. `black` is no longer a hole and `b.black` no longer a smear.
- Bone ramp: 0 `#3b3032` (was identical to the foreground), 1 `#8a4a40`, 9 `#9c3a2e`,
  15 `#5f5755` (inverts the bright/normal order).
- Dim blends 0.35 in both themes.
- Double underline rules moved to `uy` and `uy + 2.0`; curly alternates `uy` and `uy + 1.0`;
  dashed fits its period to the run width, so no runt dashes.
- Cursor drawn on the font's ascent + descent box, snapped to device pixels; the hollow state
  uses the same outer box with a 1 pt stroke in `blend(cur_rgb, base_bg, 0.4)`.
- Grid centred in the padded viewport through `grid_origin`; mouse mapping uses the same origin.
- Scrollbar thumb tinted into the family (`#4d4143`).

Verified by the critic as not bugs: the cursor is exactly one cell in both themes; the hollow
cursor's outer box matches the solid one; blink-off leaves no residue; CJK glyphs occupy exactly
two cells; row pitch is an exact 36 px dark and 38 px bone; underline and strike span exactly
their words; nothing is clipped; the thumb overlaps no content.

Deliberately not done: CJK Medium weight (needs a CJK font binding) and per-theme cursor reds.

Stills: `cook/stills/r07/{blood,bone,scrolled,unfocused,blinkoff,search}.png`. Blood and bone
inspected: sixteen separable colours in both themes, underlines clear of the glyphs, cursor on
the font box, centred grid.

Open for round 8:
- The window title is empty in `/tmp/winlist` since round 5, although the `.Title` event arrives
  and `sh.set_title` is called; suspects are `sh.pixel_size()` in `metrics()` and `bind_faces`.
- Wide glyphs sit about 1 pt left of their two-cell centre.
