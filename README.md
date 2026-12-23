# 無名英雄救公主 — Nameless Hero Saves the Princess

A DOS-era cutscene, authored with modern tools but played back by a genuine
**16-bit real-mode DOS program** targeting the **8086 / VGA Mode 13h**.

> 一位美麗的公主在城堡外散步。邪惡的巫師突然現身，召喚龍人將她擄上噴火巨龍。
> 英雄衝入，卻只能眼睜睜看著她們消失在天際……

## ▶ Demo

Open **[`demo/index.html`](demo/index.html)** (needs to be served over HTTP, e.g. GitHub Pages):

**https://yl01inve.github.io/princess_rescue_dos/demo/**

The page embeds **[js-dos](https://js-dos.com)** (the player **and** its DOSBox
emulator core are self-hosted under `demo/jsdos/`, so no external CDN is needed)
and runs the real DOS program in the browser. You can also download the self-contained bundle `demo/princess_rescue.jsdos`
and run it with any DOSBox, or use the raw `GAME.COM` + `GAME.DAT`.

## How it works

```
        modern authoring                 authentic DOS playback
   ┌───────────────────────┐        ┌──────────────────────────────┐
   │ Python + Pillow draws  │        │ 16-bit NASM .COM, real mode  │
   │ 340 frames @ 320×200   │  LZ4   │ VGA Mode 13h, decodes each   │
   │ indexed to a 256-col   │ ─────► │ frame straight to A000:0000  │
   │ VGA palette            │        │ + per-frame palette fades    │
   └───────────────────────┘        └──────────────────────────────┘
```

* `tools/artlib.py`  – palette + pixel primitives (mode-13h style, no AA)
* `tools/chars.py`   – princess / wizard / dragon-men / fire-dragon / hero sprites
* `tools/movie.py`   – the 5-scene cutscene + the rising title **無名英雄救公主**
* `tools/lz4.py`     – LZ4 block compressor (pure python) and reference decoder
* `tools/pack.py`    – writes `GAME.DAT` (palette + per-frame fade + LZ4 frames)
* `src/game.asm`     – the DOS player (the only thing that runs on the 8086)

`GAME.DAT` layout (little-endian):

```
"BCPM"  ver:u8  fps:u8  nframes:u16  maxframe:u16  usec:u32
palette[768]  fades[nframes]  { frame_len:u16, lz4_bytes... } *
```

The player decodes each LZ4 block directly into video memory, then rewrites the
VGA DAC from the 768-byte palette scaled by the frame's fade byte (0–31) — this
gives the fade-ins, the fade-outs and the white flash when the wizard appears,
without storing extra frames.

Controls: **ESC** quit · **any key** fast-forward.

## Build

```sh
# 1. render the frames + build the data file (needs python3 + Pillow + numpy)
python3 tools/movie.py      # -> build/frames.npy + sample PNGs
python3 tools/pack.py       # -> build/GAME.DAT

# 2. assemble the player (needs NASM)
nasm -f bin -o build/GAME.COM src/game.asm

# 3. (optional) package a .jsdos bundle for the web player
tools/mkbundle.sh
```

Then run `GAME.COM` in DOSBox with `GAME.DAT` next to it.

### Notes on the 8086 target

* `GAME.COM` is a plain `.COM`, 8086 instructions only, no DOS extender.
* Frames are streamed from disk and decoded **directly into `A000:0000`** so the
  player needs no 64 KB offscreen buffer.
* On a real 4.77 MHz 8086 the frame rate would be disk/CPU limited; in DOSBox the
  bundle sets `cycles=20000` to keep the intended 12 fps. The code and data are
  themselves 8086-clean.

## License

MIT — see [LICENSE](LICENSE).
