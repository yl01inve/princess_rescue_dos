"""pack.py - build GAME.DAT v2: per-frame *changed-span* RLE deltas.

For every scanline we store only the [x0,x1] span that actually changed since
the previous frame, RLE-encoded. Static background costs 0 bytes; a walking
sprite costs a ~20px span, not a 320px line.  This makes the per-frame VGA
write volume tiny -> an IBM PC/XT (4.77MHz 8086) can play it in real time.

Frame blob (per frame):
    repeat {
       u8  y            scanline 0..199
       u16 x0, u16 x1   inclusive changed span
       runs..           (count:u8, color:u8) until (x1-x0+1) pixels
    } u8 0xFF

File:
    "BCV2" ver:u8 fps:u8 nframes:u16 maxblob:u16 usec:u32
    palette[768]  fades[nframes]
    { blob_len:u16  blob } *
"""
import struct
import numpy as np
import artlib as A

OUT = "/mnt/disk3/work/21434/temp/princess_rescue_dos/build/GAME.DAT"
FRAMES = "/mnt/disk3/work/21434/temp/princess_rescue_dos/build/frames.npy"
FPS = 12


def make_fades(n):
    f = np.full(n, 16, np.uint8)

    def ramp(a, b, va, vb):
        b = min(b, n - 1)
        if b <= a:
            f[a] = vb
            return
        for k in range(a, b + 1):
            f[k] = int(round(va + (vb - va) * (k - a) / (b - a)))

    ramp(0, 6, 0, 16); ramp(54, 59, 16, 0); ramp(60, 66, 0, 16)
    ramp(98, 103, 16, 0); ramp(104, 110, 0, 16)
    f[71] = 30; f[72] = 26
    ramp(162, 167, 16, 0); ramp(168, 175, 0, 16)
    ramp(238, 243, 16, 0); ramp(244, 255, 0, 16)
    return f


def rle(seg):
    out = bytearray()
    i = 0
    n = len(seg)
    while i < n:
        c = seg[i]
        j = i + 1
        while j < n and seg[j] == c and (j - i) < 255:
            j += 1
        out.append(j - i)
        out.append(int(c))
        i = j
    return out


def main():
    fr = np.load(FRAMES)
    n = fr.shape[0]
    fades = make_fades(n)
    pal = A.PAL.astype(np.uint8)
    blobs = []
    prev = None
    px_hist = []
    for i in range(n):
        f = fr[i]
        body = bytearray()
        npx = 0
        if prev is None:
            for y in range(200):
                body.append(y); body += struct.pack("<HH", 0, 319)
                body += rle(f[y]); npx += 320
        else:
            for y in range(200):
                d = np.nonzero(f[y] != prev[y])[0]
                if d.size == 0:
                    continue
                x0 = int(d[0]); x1 = int(d[-1])
                body.append(y); body += struct.pack("<HH", x0, x1)
                body += rle(f[y, x0:x1 + 1])
                npx += (x1 - x0 + 1)
        body.append(0xFF)
        blobs.append(bytes(body))
        prev = f
        px_hist.append(npx)
    mx = max(len(b) for b in blobs)
    with open(OUT, "wb") as fp:
        fp.write(b"BCV2")
        fp.write(struct.pack("<BBHHI", 2, FPS, n, mx, 1000000 // FPS))
        fp.write(pal.tobytes())
        fp.write(fades.tobytes())
        for b in blobs:
            fp.write(struct.pack("<H", len(b)))
            fp.write(b)
    import os
    px = np.array(px_hist)
    print(f"frames={n} maxblob={mx} file={os.path.getsize(OUT)/1e6:.3f} MB")
    print(f"px written/frame: mean={px.mean():.0f} median={int(np.median(px))} "
          f"p90={int(np.percentile(px,90))} max={px.max()}")
    # 8086 write cost model: rep stosb ~ 11 cyc/byte, plus ~6 cyc/px loop overhead
    cyc = px.mean() * 17
    print(f"est 8086 @ 4.775MHz: {cyc/4.775e6*1000:.1f} ms/frame "
          f"-> ~{4.775e6/cyc:.0f} fps ceiling")
    return blobs


if __name__ == "__main__":
    main()
