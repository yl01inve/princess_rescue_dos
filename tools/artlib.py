"""artlib.py - low-level drawing utilities for the 320x200 VGA-mode13h art.

Everything works on a numpy uint8 index image (200 rows x 320 cols) with a
fixed 256-entry palette, exactly like VGA mode 13h.  No anti-aliasing: this is
authentic planar/VGA-era pixel art.
"""
import numpy as np
from PIL import Image

W, H = 320, 200


# ----------------------------------------------------------------------------
# palette
# ----------------------------------------------------------------------------
def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def ramp(stops, n):
    """Interpolate a list of RGB stops into n colours."""
    stops = np.array(stops, float)
    out = []
    for i in range(n):
        t = 0.0 if n == 1 else i / (n - 1) * (len(stops) - 1)
        j = int(t)
        f = t - j
        if j >= len(stops) - 1:
            j = len(stops) - 2
            f = 1.0
        out.append(tuple((stops[j] + (stops[j + 1] - stops[j]) * f).astype(int)))
    return out


def build_palette():
    """Return (palette(256x3 uint8), idx dict name->(start,count))."""
    pal = []
    idx = {}

    def add(name, colors):
        start = len(pal)
        pal.extend(colors)
        idx[name] = (start, len(colors))
        return start

    # 0..: a master ordered palette.  Named ramps get contiguous runs so the
    # runtime can do palette tricks (fire flicker, title shimmer, fades).
    add("DARK", [(6, 6, 12), (12, 10, 22), (20, 18, 36)])
    add("SKY", ramp([(14, 10, 46), (30, 22, 88), (66, 34, 112), (120, 48, 118),
                     (176, 70, 118), (222, 108, 122), (246, 158, 140),
                     (255, 206, 168)], 28))
    add("CLOUD", ramp([(70, 60, 110), (120, 96, 130), (176, 140, 150),
                       (222, 190, 180), (255, 232, 214)], 8))
    add("STONE", ramp([(28, 26, 38), (52, 50, 66), (82, 80, 96),
                       (114, 112, 128), (150, 148, 162), (188, 186, 198)], 10))
    add("ROOF", ramp([(40, 14, 22), (74, 22, 30), (116, 36, 40),
                      (160, 60, 52)], 6))
    add("GRASS", ramp([(16, 34, 20), (26, 52, 28), (40, 74, 36),
                       (58, 98, 48), (86, 126, 60)], 10))
    add("PATH", ramp([(46, 34, 22), (78, 58, 36), (116, 90, 58),
                      (156, 126, 84)], 6))
    add("TRUNK", ramp([(30, 20, 14), (58, 40, 26), (92, 66, 40)], 4))
    add("LEAF", ramp([(14, 30, 18), (24, 48, 26), (38, 70, 34), (58, 96, 44)], 8))
    add("WATER", ramp([(14, 26, 54), (22, 42, 84), (34, 64, 118),
                       (58, 96, 150), (96, 140, 186)], 8))
    # --- characters -------------------------------------------------------
    add("SKIN", ramp([(96, 54, 40), (150, 92, 66), (206, 150, 108),
                      (240, 194, 150)], 4))
    add("HAIR", ramp([(70, 40, 12), (120, 76, 20), (176, 124, 34),
                      (222, 178, 70), (250, 224, 140)], 5))
    add("DRESS", ramp([(150, 130, 140), (196, 178, 186), (226, 214, 220),
                       (248, 244, 246)], 5))   # white / silver gown
    add("PINK", ramp([(150, 40, 70), (198, 64, 96), (230, 108, 130),
                      (248, 164, 178)], 5))
    add("WROBE", ramp([(22, 12, 40), (44, 24, 72), (72, 40, 108),
                       (108, 62, 148), (150, 96, 188)], 6))
    add("MAGIC", ramp([(60, 60, 120), (110, 110, 200), (170, 170, 250),
                       (230, 230, 255)], 5))
    add("SCALE", ramp([(18, 40, 26), (30, 66, 40), (48, 96, 56),
                       (74, 128, 74), (110, 162, 96)], 6))  # dragonman green
    add("DRAGON", ramp([(70, 14, 12), (120, 24, 18), (172, 42, 24),
                        (216, 78, 32), (244, 128, 52)], 7))
    add("BELLY", ramp([(180, 150, 80), (216, 190, 118), (244, 226, 160)], 4))
    add("FIRE", ramp([(90, 8, 4), (170, 30, 6), (236, 96, 12),
                      (252, 168, 30), (255, 226, 96), (255, 250, 208)], 8))
    add("STEEL", ramp([(30, 36, 48), (58, 68, 86), (92, 104, 126),
                       (134, 146, 170), (182, 192, 212)], 6))
    add("CAPE", ramp([(80, 14, 24), (128, 26, 36), (176, 46, 50),
                      (214, 80, 70)], 5))
    add("GOLD", ramp([(96, 62, 10), (150, 102, 18), (210, 154, 34),
                      (244, 200, 74), (255, 236, 160)], 8))
    add("PURPLE_SKIN", ramp([(30, 26, 40), (60, 54, 78), (100, 92, 120)], 3))
    # --- 日系 (anime) extras ---
    add("SAKURA", ramp([(150, 60, 92), (208, 110, 142), (238, 160, 186),
                        (255, 214, 226)], 5))
    add("IRIS", ramp([(24, 62, 96), (44, 112, 156), (86, 168, 198),
                      (156, 214, 228)], 5))
    add("EYEW", [(206, 216, 232), (240, 244, 250), (255, 255, 255)])
    add("GLOW", ramp([(120, 90, 40), (200, 160, 74), (250, 220, 142),
                      (255, 250, 220)], 5))
    add("BLACK", [(0, 0, 0)])
    add("WHITE", [(255, 255, 255)])

    # pad up to 256 with a neutral grey ramp (spare)
    while len(pal) < 256:
        t = (len(pal)) / 256.0
        pal.append((int(40 + 120 * t), int(40 + 120 * t), int(48 + 120 * t)))
    return np.array(pal[:256], np.uint8), idx


PAL, IDX = build_palette()


def load_pal_png(path):
    """Save a swatch of the palette for eyeballing."""
    sw = np.zeros((16, 16, 3), np.uint8)
    for i in range(256):
        sw[i // 16, i % 16] = PAL[i]
    Image.fromarray(sw).resize((256, 256), Image.NEAREST).save(path)


# ----------------------------------------------------------------------------
# primitives
# ----------------------------------------------------------------------------
def new_img(fill=0):
    return np.full((H, W), fill, np.uint8)


def save(img, path, scale=1):
    im = Image.fromarray(img, mode="P")
    im.putpalette(PAL.flatten().tolist())
    if scale != 1:
        im = im.resize((W * scale, H * scale), Image.NEAREST)
    im.save(path)


def hband(img, y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 >= x0:
        img[y, x0:x1 + 1] = c


def rect(img, x0, y0, x1, y1, c):
    y0 = max(0, y0); y1 = min(H - 1, y1)
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 >= x0 and y1 >= y0:
        img[y0:y1 + 1, x0:x1 + 1] = c


def vgrad(img, y0, y1, x0, x1, colors):
    n = len(colors)
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, (y1 - y0))
        ci = colors[min(n - 1, int(t * n))]
        hband(img, y, x0, x1, ci)


def dither_grad(img, y0, y1, x0, x1, c_top, c_bot, density_top, density_bot):
    """4x4 ordered dither gradient between two colours."""
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6],
                      [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, (y1 - y0))
        d = density_top + (density_bot - density_top) * t
        for x in range(x0, x1 + 1):
            if bayer[y & 3, x & 3] < d:
                img[y, x] = c_bot
            else:
                img[y, x] = c_top


def disc(img, cx, cy, r, c):
    ellipse(img, cx, cy, r, r, c)


def ellipse(img, cx, cy, rx, ry, c, fill=True):
    rx = max(0, rx); ry = max(0, ry)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= H:
            continue
        dy = (y - cy) / ry if ry else 0
        v = 1 - dy * dy
        if v < 0:
            continue
        hx = int(rx * (v ** 0.5))
        if fill:
            hband(img, y, int(cx - hx), int(cx + hx), c)
    # outline edge
    return


def ellipse_outline(img, cx, cy, rx, ry, c):
    import math
    n = max(8, int((rx + ry) * 2.2))
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    poly_outline(img, pts, c)


def poly(img, pts, c):
    pts = [(float(x), float(y)) for x, y in pts]
    ys = [p[1] for p in pts]
    y0 = max(0, int(min(ys)))
    y1 = min(H - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, yy0 = pts[i]
            x1, yy1 = pts[(i + 1) % n]
            if yy0 == yy1:
                continue
            if (y >= min(yy0, yy1)) and (y < max(yy0, yy1)):
                t = (y - yy0) / (yy1 - yy0)
                xs.append(x0 + (x1 - x0) * t)
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hband(img, y, int(round(xs[i])), int(round(xs[i + 1])), c)


def line(img, x0, y0, x1, y1, c):
    x0 = int(x0); y0 = int(y0); x1 = int(x1); y1 = int(y1)
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        if 0 <= x0 < W and 0 <= y0 < H:
            img[y0, x0] = c
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def poly_outline(img, pts, c):
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1v = pts[(i + 1) % n]
        line(img, x0, y0, x1, y1v, c)


def stamp(img, sprite, ox, oy, key=None):
    """Blit a small index array onto img, skipping key colour if given."""
    sh, sw = sprite.shape
    for y in range(sh):
        yy = oy + y
        if yy < 0 or yy >= H:
            continue
        for x in range(sw):
            xx = ox + x
            if xx < 0 or xx >= W:
                continue
            v = sprite[y, x]
            if key is not None and v == key:
                continue
            img[yy, xx] = v


def pset(img, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = c
