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
   │ 340 frames @ 320×200   │ span-  │ VGA Mode 13h; writes only the │
   │ indexed to a 256-col   │ delta  │ changed spans of each frame   │
   │ VGA palette            │ ─────► │ + per-frame palette fades     │
   └───────────────────────┘        └──────────────────────────────┘
```

* `tools/artlib.py`  – palette + pixel primitives (mode-13h style, no AA)
* `tools/chars.py`   – princess / wizard / dragon-men / fire-dragon / hero sprites
* `tools/movie.py`   – the 5-scene cutscene + the rising title **無名英雄救公主**
* `tools/lz4.py`     – LZ4 block compressor (legacy; kept for reference)
* `tools/pack.py`    – writes `GAME.DAT` (span-delta frames + per-frame fades)
* `src/game.asm`     – the DOS player (the only thing that runs on the 8086)

`GAME.DAT` layout (little-endian):

```
"BCV2"  ver:u8  fps:u8  nframes:u16  maxspan:u16  usec:u32
palette[768]  fades[nframes]  { blob_len:u16, blob... } *
   blob = { y:u8, x0:u16, x1:u16, run{ len:u16, color:u8 }... }...  0xFF
```

Instead of whole frames, each entry is a **changed-span delta**: only the
scanlines that differ from the previous frame are written, and inside them only
the changed runs (RLE). A typical frame touches ~2.5 k of the 64 k pixels. The
VGA DAC is rewritten from the 768-byte palette scaled by the frame's fade byte
(0–31) — this gives the fade-ins, the fade-outs and the white flash when the
wizard appears, without storing extra frames.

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

* `GAME.COM` is a plain `.COM` using **8086 instructions only** (no 186/286
  opcodes, no `int 15h`), no DOS extender. Timing uses the BIOS tick (`int 1Ah`),
  which the XT BIOS provides.
* Frames are **deltas applied in place** to `A000:0000`; the player needs no
  64 KB offscreen buffer — only the changed scanline spans are written.

### Hardware requirements (important)

* **A stock IBM XT/PC cannot show this** — it needs **VGA (Mode 13h)**, but
  original XT/PC machines ship with CGA or MDA. You must add an **8-bit ISA VGA
  card**.
* The 0.49 MB `GAME.DAT` also does not fit a 360 KB floppy; run it from a hard
  disk (or a high-density drive).

With VGA + HDD the CPU side is XT-class: measured in DOSBox `core=normal`, the
animation draws all 340 frames at **12 fps down to `cycles=250`** (~0.25 MIPS ≈
XT instruction rate) and only slips past that around `cycles≈150`. Caveat:
DOSBox does **not** emulate 8-bit-ISA disk/VGA wait states, and this has **not**
been verified on 8088-cycle-accurate hardware — so treat real-XT 12 fps as
*borderline*; switching the header `fps` byte to 10 adds comfortable margin.

## License

MIT — see [LICENSE](LICENSE).
