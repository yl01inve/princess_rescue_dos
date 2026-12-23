"""pack.py - build GAME.DAT (palette + per-frame fade + LZ4 frames)."""
import sys, struct
import numpy as np
import lz4
import artlib as A

OUT = "/mnt/disk3/work/21434/temp/princess_rescue_dos/build/GAME.DAT"
FRAMES = "/mnt/disk3/work/21434/temp/princess_rescue_dos/build/frames.npy"

FPS = 12
# scene boundaries
SCENES = [0, 60, 104, 168, 244, 340]


def make_fades(n):
    f = np.full(n, 16, np.uint8)

    def ramp(a, b, va, vb):
        b = min(b, n - 1)
        if b <= a:
            f[a] = vb; return
        for k in range(a, b + 1):
            t = (k - a) / (b - a)
            f[k] = int(round(va + (vb - va) * t))

    ramp(0, 6, 0, 16)          # fade in A
    ramp(54, 59, 16, 0)        # out A
    ramp(60, 66, 0, 16)        # in B
    ramp(98, 103, 16, 0)       # out B
    ramp(104, 110, 0, 16)      # in C
    f[71] = 30; f[72] = 26     # wizard summon flash
    ramp(162, 167, 16, 0)      # out C
    ramp(168, 175, 0, 16)      # in D
    ramp(238, 243, 16, 0)      # out D
    ramp(244, 255, 0, 16)      # in E (title)
    return f


def main():
    fr = np.load(FRAMES)
    n, h, w = fr.shape
    assert (h, w) == (200, 320)
    fades = make_fades(n)
    pal = A.PAL.astype(np.uint8)           # 256x3 (8-bit)
    comps = []
    mx = 0
    for i in range(n):
        c = lz4.compress(fr[i].tobytes())
        comps.append(c)
        mx = max(mx, len(c))
    with open(OUT, "wb") as fp:
        fp.write(b"BCPM")
        fp.write(struct.pack("<BBHHI", 1, FPS, n, mx, 1000000 // FPS))
        fp.write(pal.tobytes())
        fp.write(fades.tobytes())
        for c in comps:
            fp.write(struct.pack("<H", len(c)))
            fp.write(c)
    total = sum(len(c) for c in comps)
    import os
    print(f"frames={n} maxframe={mx} total_compressed={total} "
          f"({total/1e6:.2f} MB) file={os.path.getsize(OUT)/1e6:.2f} MB")


if __name__ == "__main__":
    main()
