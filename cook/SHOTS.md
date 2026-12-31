# Shots

There are no external reference images: the reference is the token set in `BRIEF.md`. Every round
renders the same two shots with `bloody --shot`, so stills are comparable round to round.

| Shot | Command | What to check |
|---|---|---|
| S01 blood (dark, default config) | `./bloody --shot cook/stills/rNN/blood.png` | surface, bone text, red block cursor, ANSI 16, bold/italic/bold-italic faces, wide CJK on the grid |
| S02 bone (light, config applied) | `HOME=<fake home with theme=bone, font-size=14, padding-x=24, cursor=bar> ./bloody --shot cook/stills/rNN/bone.png` | same content on paper, bar cursor, padding and size from the config |
| S03 scrolled | `./bloody --shot cook/stills/rNN/scrolled.png scrolled` | scrollbar thumb in the accent colour, only while the viewport is in the history |
| S04 unfocused | `./bloody --shot cook/stills/rNN/unfocused.png unfocused` | hollow cursor, no blink, no filled block |

The sample screen fed by `--shot` is fixed in `main.blood`: title line, style line, 16 colours,
reverse and background spans, a wide-glyph line, a truecolour line.
