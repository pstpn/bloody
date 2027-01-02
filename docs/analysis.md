# Analysis: what exists, and what bloody takes from it

## Method

Every terminal below was read from its own published material: benchmark posts, release notes,
source layout, and the numbers its authors report on their own hardware. Where two terminals were
measured on the same machine (the Tern and zt tables), that is stated. Bloody's own numbers were
measured on the build machine (macOS 27.0.1, Apple silicon) with `bloody --bench`; see the last
section for exactly what that covers.

## The field

| Terminal | Stack | Platform | App size | Throughput | Memory at rest | Start to shell |
|---|---|---|---|---|---|---|
| **bloody 0.1** | Blood, Metal | macOS | 3.2 MB app / 2.45 MB binary | 360 MB/s parse+grid | 150 MB | 178 ms to window |
| Tern | Rust, AppKit + Metal | macOS | 1.6 MB app / 1.3 MB binary | 302.8 MB/s plain, 391 dense, 377 CJK, 266 coloured | 30.7 MB (41.3 with full scrollback) | 56 ms |
| Rio 0.5.29 | Rust, wgpu | macOS/Linux/BSD | — | 296 MB/s | 33.9 MB | 190 ms |
| Ghostty 1.4.0 | Zig, Metal/OpenGL | macOS/Linux | — | 166.7 MB/s | 71.8 MB | 184 ms |
| Alacritty 0.17.0 | Rust, OpenGL | cross | — | 146 MB/s | 46.3 MB | 202 ms |
| kitty 0.50.0 | C + Python, OpenGL | cross | — | 134.6 MB/s | 95.4 MB | 358 ms |
| iTerm2 3.7.7 | Obj-C, AppKit | macOS | — | 93 MB/s | 161 MB | 654 ms |
| WezTerm | Rust, WebGPU | cross | — | 51 MB/s | 48.7 MB | 168 ms |
| Apple Terminal 2.15 | Obj-C, AppKit | macOS | — | 41.5 MB/s | 40.9 MB | 738 ms |
| zt | Zig, X11 | Linux | — | 88 MB/s dense ASCII | 2.3 MB PSS | 5.3 ms |
| foot | C, Wayland | Linux | — | 40 MB/s dense ASCII | 10 MB PSS | 46 ms |
| st | C, X11 | Linux | — | 29 MB/s dense ASCII | — | 43 ms |
| xterm | C, X11 | Linux | — | — | — | 23 ms |

Tern's row and the five macOS rows under it come from one Mac mini run, so those seven are
comparable with each other. The zt block comes from zt's own Linux run and is comparable only
within itself. Competitor app bundles in the Tern run were 42–254 MB.

Also surveyed, without comparable public numbers: Warp (no benchmark flag), Hyper, GNOME
Terminal, Windows Terminal, zutty. And one in-language neighbour: `apps/bterm` in the Blood
repository, a full terminal (tabs, splits, TOML config, 42 themes, command palette, inspector,
kitty graphics, WebSocket remote) whose `main.blood` is about 280 KB and which pulls `http`,
`tls` and `image` in through `pkg/ui/terminal`.

## What the numbers say

1. **Input latency is frame policy, not CPU versus GPU.** The cotty research note (2026-11)
   measured key-to-screen across renderers: CPU-rasterised terminals were the fastest in their
   tests. Dropping kitty's input delay, shortening its repaint delay and turning vsync off took
   it from 23.8 ms to 10.7 ms. Lowering st's minimum frame delay from 8 ms to 2 ms took it from
   14.2 ms to 6.2 ms. A missed frame costs a whole refresh. Conclusion for bloody: never gate a
   frame on a timer, draw on the same wake-up that produced the bytes.
2. **Throughput is mostly the parser.** Ghostty's rewrite moved its parser from 128 MB/s to
   725 MB/s and end-to-end numbers by 25–55%. Multiplexers in the path halve throughput. So the
   emulator is the thing to pick first, and the reason bloody uses `vt`, which has a SIMD ASCII
   fast path and 8-byte cells.
3. **Memory is what you link.** The spread from 2.3 MB (zt) to 161 MB (iTerm2) is frameworks,
   glyph caches and scrollback policy, not the grid.
4. **Size follows scope.** Tern ships 26k lines and 1.3 MB; kitty, Ghostty and iTerm2 ship
   42–254 MB bundles because they carry tabs, splits, themes, image protocols, remote sessions
   and plugin hosts.

## What bloody takes, and from whom

| From | Idea |
|---|---|
| Tern | Metal through the platform UI stack, one binary, no runtime; measure rather than claim |
| zt | Draw only what changed, keep the idle footprint tiny, no background machinery |
| cotty | Frame on the wake-up, never on a timer; no input delay, no vsync wait |
| Ghostty | Treat the parser as the hot path and pick it before the renderer |
| st | The smallest thing that is still a terminal: one window, one shell |
| bterm | The proven Blood wiring for window host, pty and low-level scene loop |

## What bloody deliberately leaves out

`pkg/ui/terminal` (the widget bterm uses) is not a dependency: it pulls `http`, `tls`, `image`
and kitty transfer C, which would cost binary size and memory for features v0 does not have.
`ui.app` is not a dependency either, because it can only provide `ui.WindowHost` when nothing
else in the workspace depends on it.

Not in v0: tabs, splits, hyperlinks, IME preedit, keybindings, kitty graphics, remote sessions.

## Measured on the same machine

macOS 27.0.1, Apple M3 Pro (M3 Pro, 18 GB), default settings of each terminal, same 24 MB
ANSI-coloured file. Harness: `scripts/bench.py`. Runs were taken while the machine was busy
(load average 4–10), so absolute numbers move with load; the ratios hold.

| Terminal | Version | Throughput (MB/s) | Launch to window (ms) | Memory at rest (MB) | App size (MB) |
|---|---|---:|---:|---:|---:|
| bloody | 0.1.0 | 92 | 178 | 150 | 3.2 |
| Ghostty | 1.4.0 | 125 | 377 | 163 | 69.0 |
| Alacritty | 0.17.0 | 103 | 249 | 75 | 14.6 |
| kitty | 0.51.1 | 87 | 393 | 180 | 387.9 |
| WezTerm | 20240203 | 43 | 238 | 57 | 266.1 |
| Terminal | 27.0.1 | 20 | 370 | 42 | 7.6 |
| iTerm2 | 3.7.2 | 10 | 764 | 234 | 199.7 |

- **Throughput**: time for `cat` of the 24 MB ANSI-coloured file to finish writing into the
  terminal's pty, median of 3–5 runs. The pty backpressure includes the parser and the render
  loop, but not a frame-level latency measurement.
- **Launch to window**: spawn to first on-screen window via `CGWindowListCopyWindowInfo`,
  median of 3 runs; the shell prompt is not included.
- **Memory**: `footprint` `phys_footprint` of the main process with one idle shell after 3.5 s.
- **App size**: total size of the `.app` bundle.

## Bloody's own numbers, and what they cover

- **360 MB/s** — `bloody --bench` on the 24 MB file of coloured output: `vt.Terminal.feed` in
  64 KiB chunks plus one `snapshot_into` per round, single thread, no window, no GPU. This is
  the same shape as vtebench and kitty's parser benchmark, so it is comparable with published
  parser figures, not with end-to-end rendering figures. It is load-dependent.
- **92 MB/s** — end-to-end throughput in the table above: the same 24 MB file written through a
  pty into the real window, with frame pacing (one frame per 16 ms during a flood) and batched
  reads.
- **150 MB** — `footprint` on a running instance with an idle zsh after 3.5 s; RSS is mostly
  shared framework pages and Metal buffers. Earlier builds without the present fix measured
  59 MB at rest because nothing was ever drawn.
- **178 ms** — launch to first on-screen window in the table above.
- **2.45 MB** — the release binary, `blood build --release --opt 3 --lto thin`.

Not measured yet: key-to-screen latency with a high-speed camera or an input-injection harness.
