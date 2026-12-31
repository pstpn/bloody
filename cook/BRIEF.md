# Brief

## Target
`bloody`, a macOS terminal in Blood. The subject is a terminal: text on a surface, a cursor, a
prompt. The point of view: an oxblood-black surface, bone-white text, and one saturated element,
an arterial-red cursor. Chrome stays invisible until it has something to say.

## Bar
| Dimension | Bar |
|---|---|
| Palette | surface, text and cursor read as one family; ANSI 16 distinguishable at a glance in both themes |
| Type | real Regular/Bold/Italic/BoldItalic faces; CJK and other wide scalars sit on the column grid |
| Layout | generous padding, 1.18 line height, no visible chrome except a scrollbar thumb while scrolled |
| Detail | cursor states: solid, blinking, hollow when unfocused; underline and strike drawn, not faked |
| Motion | cursor blink only; nothing else moves on its own |
| Performance | keep 360 MB/s parse+grid, 25 MB footprint, under 3 MB binary |

Stills are judged by eye against the tokens above; there are no external reference images.

## Rules
- Zero external assets: everything is drawn by `main.blood` through `ui` and `vt`.
- No new dependencies. `ui.terminal`, `http`, `tls` stay out.
- One accent colour. If a second saturated thing appears on screen, it is a bug.
- Blood laws: `blood check` and `blood lint` clean, one small test per new branch of logic.

## Time
Small job, hard cap: this session. Rounds continue while the user is away; no long renders.

## Deliverable
`main.blood` plus `dist/bloody.app` installed in `/Applications`, docs updated, pushed to
`pstpn/bloody`.

## Permissions
Commit and push to the private repo as the user, install to `/Applications`, no public posts.
