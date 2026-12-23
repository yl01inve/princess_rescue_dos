"""movie.py - builds the full cutscene frame-by-frame (320x200 VGA indices)."""
import numpy as np
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import artlib as A
import chars as C
from artlib import IDX, PAL

W, H = 320, 200
SKY = IDX["SKY"][0]; SKYN = IDX["SKY"][1]
ST = STONE = IDX["STONE"][0]
RF = IDX["ROOF"][0]
GR = IDX["GRASS"][0]
PA = IDX["PATH"][0]
TRUNK = IDX["TRUNK"][0]
LF = IDX["LEAF"][0]
MAGIC = IDX["MAGIC"][0]
FIRE = IDX["FIRE"][0]
GOLD = IDX["GOLD"][0]
SAKU = IDX["SAKURA"][0]
BLACK = IDX["BLACK"][0]
WHITE = IDX["WHITE"][0]
HORIZON = 120

FPS = 12
SCENE_A = 60   # princess walks
SCENE_B = 44   # wizard appears
SCENE_C = 64   # dragon-men + dragon
SCENE_D = 76   # take-off, hero misses
SCENE_E = 96   # title
TOTAL = SCENE_A + SCENE_B + SCENE_C + SCENE_D + SCENE_E


def sc(r, i):
    return r + i


# ---------------------------------------------------------------------------
# backgrounds
# ---------------------------------------------------------------------------
def draw_sky(img, horizon=HORIZON):
    for y in range(0, horizon + 1):
        t = y / horizon
        ci = SKY + min(SKYN - 1, int((t ** 1.5) * (SKYN - 1)))
        A.hband(img, y, 0, W - 1, ci)


def draw_cloud(img, x, y, w, tone=0):
    b = SKY + 17 + tone
    A.hband(img, y, x, x + w, b + 2)
    A.hband(img, y + 1, x + 5, x + w + 6, b + 4)
    A.hband(img, y + 2, x + 12, x + w + 2, b + 1)
    A.hband(img, y - 1, x + 6, x + w - 10, b + 3)
    A.hband(img, y + 3, x + 18, x + w - 2, b)


def draw_mountains(img, horizon):
    A.poly(img, [(-10, horizon), (40, horizon - 40), (78, horizon - 12),
                 (122, horizon - 50), (168, horizon - 10),
                 (214, horizon - 36), (268, horizon - 8),
                 (330, horizon)], sc(SKY, 1))
    A.poly(img, [(-10, horizon), (28, horizon - 20), (66, horizon - 5),
                 (108, horizon - 24), (156, horizon - 4),
                 (206, horizon - 18), (300, horizon - 3),
                 (330, horizon)], sc(SKY, 0))


def draw_castle(img, cx, basey, s=1.0):
    body = sc(ST, 2); dk = sc(ST, 1); lite = sc(ST, 4)
    roof = sc(RF, 1); warm = sc(GOLD, 5)

    def R(x0, y0, x1, y1, c):
        xa = int(cx + min(x0, x1) * s); xb = int(cx + max(x0, x1) * s)
        ya = int(basey - max(y0, y1) * s); yb = int(basey - min(y0, y1) * s)
        A.rect(img, xa, ya, xb, yb, c)

    for tx in (-64, 64):
        R(tx - 13, 0, tx + 13, 64, body)
        R(tx - 13, 0, tx - 8, 64, dk)
        R(tx + 8, 0, tx + 13, 64, lite)
        A.poly(img, [(cx + (tx - 17) * s, basey - 64 * s),
                     (cx + (tx + 17) * s, basey - 64 * s),
                     (cx + tx * s, basey - 96 * s)], roof)
        A.poly(img, [(cx + tx * s, basey - 96 * s),
                     (cx + (tx + 17) * s, basey - 64 * s),
                     (cx + tx * s, basey - 64 * s)], sc(RF, 0))
        R(tx - 3, 40, tx + 3, 52, warm)
    R(-52, 0, 52, 42, body)
    R(-52, 0, 52, 8, dk)
    for i in range(7):
        x = -50 + i * 15
        R(x, 42, x + 8, 50, body)
        R(x + 8, 42, x + 9, 50, dk)
    R(-24, 42, 24, 78, body)
    R(-24, 42, -16, 78, dk)
    R(16, 42, 24, 78, lite)
    for i in range(3):
        x = -24 + i * 17
        R(x, 78, x + 9, 85, body)
    A.poly(img, [(cx - 28 * s, basey - 85 * s), (cx + 28 * s, basey - 85 * s),
                 (cx, basey - 122 * s)], roof)
    A.poly(img, [(cx, basey - 122 * s), (cx + 28 * s, basey - 85 * s),
                 (cx, basey - 85 * s)], sc(RF, 0))
    R(-6, 56, 6, 70, warm)
    A.poly(img, [(cx - 13 * s, basey), (cx + 13 * s, basey),
                 (cx + 13 * s, basey - 22 * s), (cx, basey - 34 * s),
                 (cx - 13 * s, basey - 22 * s)], sc(ST, 0))
    A.poly(img, [(cx - 9, basey), (cx + 9, basey),
                 (cx + 9, basey - 20), (cx, basey - 29),
                 (cx - 9, basey - 20)], sc(SKY, 2))
    for bx in (-30, 30):
        R(bx, 50, bx + 1, 78, sc(ST, 3))
        A.poly(img, [(cx + (bx + 1) * s, basey - 78 * s),
                     (cx + (bx + 12) * s, basey - 74 * s),
                     (cx + (bx + 1) * s, basey - 62 * s)], sc(IDX["PINK"][0], 2))


def draw_ground(img, horizon):
    for y in range(horizon, H):
        t = (y - horizon) / (H - horizon)
        ci = GR + min(IDX["GRASS"][1] - 1, int((0.3 + t * 0.7) * 4))
        A.hband(img, y, 0, W - 1, ci)


def draw_path(img, horizon, cx):
    for y in range(horizon + 6, H):
        t = (y - horizon - 6) / (H - horizon - 6)
        wd = int(4 + 40 * (t ** 1.4))
        A.hband(img, y, cx - wd, cx + wd, PA + min(3, int(t * 3)))


def draw_tree(img, tx, basey, th):
    A.rect(img, tx - 2, basey - th, tx + 2, basey, TRUNK + 1)
    A.poly(img, [(tx, basey - th - 22), (tx - 16, basey - th + 4),
                 (tx + 16, basey - th + 4)], LF + 1)
    A.poly(img, [(tx, basey - th - 30), (tx - 13, basey - th - 8),
                 (tx + 13, basey - th - 8)], LF + 2)
    A.poly(img, [(tx - 3, basey - th - 20), (tx + 8, basey - th - 14),
                 (tx + 2, basey - th + 2)], LF + 3)


def build_castle_bg():
    img = A.new_img(0)
    draw_sky(img)
    draw_cloud(img, 30, 40, 40)
    draw_cloud(img, 200, 56, 34, 1)
    draw_cloud(img, 120, 24, 26, 0)
    draw_sun(img, 258, 88, 13)
    draw_mountains(img, HORIZON)
    draw_ground(img, HORIZON)
    draw_castle(img, 112, 150, 1.0)
    draw_path(img, HORIZON, 112)
    draw_tree(img, 22, 176, 44)
    draw_tree(img, 300, 182, 50)
    draw_tree(img, 286, 168, 30)
    return img


def build_title_bg():
    img = A.new_img(0)
    # night gradient
    for y in range(H):
        t = y / H
        ci = SKY + int((1 - t) * 4)
        A.hband(img, y, 0, W - 1, ci)
    # deep vignette to dark blue
    for y in range(H):
        t = y / H
        A.hband(img, y, 0, W - 1, sc(IDX["DARK"][0], 1) if t > 0.0 else 0)
    # stars
    rng = np.random.RandomState(7)
    for _ in range(120):
        x = rng.randint(0, W); y = rng.randint(0, H - 40)
        img[y, x] = WHITE if rng.rand() > 0.6 else sc(SKY, SKYN - 2)
    # distant castle silhouette at bottom
    for y in range(H - 40, H):
        t = (y - (H - 40)) / 40
        A.hband(img, y, 0, W - 1, sc(IDX["DARK"][0], int(1 + t)))
    draw_castle_silhouette(img, 160, H - 6, 0.85)
    return img


def draw_castle_silhouette(img, cx, basey, s):
    c = sc(IDX["DARK"][0], 2)

    def R(x0, y0, x1, y1):
        A.rect(img, int(cx + min(x0, x1) * s), int(basey - max(y0, y1) * s),
               int(cx + max(x0, x1) * s), int(basey - min(y0, y1) * s), c)

    for tx in (-64, 64):
        R(tx - 13, 0, tx + 13, 60)
        A.poly(img, [(cx + (tx - 17) * s, basey - 60 * s),
                     (cx + (tx + 17) * s, basey - 60 * s),
                     (cx + tx * s, basey - 90 * s)], c)
    R(-52, 0, 52, 40)
    R(-24, 40, 24, 74)
    A.poly(img, [(cx - 28 * s, basey - 80 * s), (cx + 28 * s, basey - 80 * s),
                 (cx, basey - 116 * s)], c)


def draw_sun(img, cx, cy, r):
    for rr in range(r + 10, r, -1):
        t = (rr - r) / 10.0
        ci = SKY + max(6, int((SKYN - 1) * (1 - t) * 0.9))
        A.disc(img, cx, cy, rr, ci)
    A.disc(img, cx, cy, r, sc(SKY, SKYN - 1))
    A.disc(img, cx, cy, r - 3, WHITE)


# replace the bad reference
def _sun(img, cx, cy, r):
    draw_sun(img, cx, cy, r)


# ---------------------------------------------------------------------------
# title
# ---------------------------------------------------------------------------
FONT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
KEY = 254


def text_mask(text, size):
    font = ImageFont.truetype(FONT, size, index=0)
    tmp = ImageDraw.Draw(Image.new("L", (8, 8)))
    bbox = tmp.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0] + 8
    th = bbox[3] - bbox[1] + 8
    im = Image.new("L", (tw, th), 0)
    d = ImageDraw.Draw(im)
    d.text((4 - bbox[0], 4 - bbox[1]), text, fill=255, font=font)
    return im


def make_title(text, target_w=292, size=64):
    m = text_mask(text, size)
    scale = target_w / m.width
    nw = target_w
    nh = int(m.height * scale)
    m = m.resize((nw, nh), Image.LANCZOS)
    mask = np.asarray(m, np.uint8)
    solid = mask > 110
    # outline via dilation
    dil = np.asarray(m.filter(ImageFilter.MaxFilter(5)), np.uint8) > 60
    glow = np.asarray(m.filter(ImageFilter.GaussianBlur(3.5)), np.uint8)
    out = np.full((nh, nw), KEY, np.uint8)
    # glow first
    gy, gx = np.where((glow > 25) & (~dil))
    for (yy, xx) in zip(gy, gx):
        v = glow[yy, xx]
        out[yy, xx] = sc(FIRE, 1 + min(4, v // 55))
    # outline
    oy, ox = np.where(dil & (~solid))
    out[oy, ox] = sc(IDX["ROOF"][0], 0)
    # gold text gradient + specular
    sy, sx = np.where(solid)
    for (yy, xx) in zip(sy, sx):
        t = yy / max(1, nh - 1)
        if t < 0.18:
            ci = sc(GOLD, 7)
        elif t < 0.5:
            ci = sc(GOLD, 6 - int(t * 4))
        else:
            ci = sc(GOLD, max(1, 5 - int((t - 0.5) * 8)))
        out[yy, xx] = ci
    # add bright top bevel line
    for xx in sx:
        pass
    return out


def stamp_keyed(img, sprite, ox, oy):
    sh, sw = sprite.shape
    for y in range(sh):
        yy = oy + y
        if yy < 0 or yy >= H:
            continue
        row = sprite[y]
        for x in range(sw):
            xx = ox + x
            if xx < 0 or xx >= W:
                continue
            v = row[x]
            if v == KEY:
                continue
            img[yy, xx] = v


def sparkles(img, cx, cy, rad, n, seed):
    rng = np.random.RandomState(seed)
    for _ in range(n):
        a = rng.rand() * 6.283
        r = rng.rand() * rad
        x = int(cx + r * math.cos(a)); y = int(cy + r * math.sin(a))
        if 0 <= x < W and 0 <= y < H:
            img[y, x] = sc(MAGIC, 2 + rng.randint(0, 3))


def petal(img, x, y, c):
    A.pset(img, x, y, c + 3)
    A.pset(img, x + 1, y, c + 2)
    A.pset(img, x, y + 1, c + 2)
    A.pset(img, x - 1, y + 1, c + 1)


def draw_petals(img, f, n, seed, top=0, bot=175):
    rng = np.random.RandomState(seed)
    span = max(1, bot - top)
    for i in range(n):
        x0 = int(rng.randint(0, W))
        y0 = int(rng.randint(0, span))
        spd = 0.8 + rng.rand() * 1.8
        ph = rng.rand() * 6.283
        x = int(x0 + 16 * math.sin(f * 0.15 + ph) - f * spd * 0.6) % W
        y = int(top + (y0 + f * spd) % span)
        petal(img, x, y, SAKU)


def magic_column(img, cx, top, bot, w, t):
    for y in range(top, bot):
        hw = int(w * (0.4 + 0.6 * t))
        ci = sc(MAGIC, 1 + (y // 3) % 3)
        A.hband(img, y, cx - hw, cx + hw, ci)


# ---------------------------------------------------------------------------
# scenes
# ---------------------------------------------------------------------------
def scene_A(img, f, bg):
    img[:] = bg
    t = f / (SCENE_A - 1)
    px = int(70 + (150 - 70) * t)
    bob = 1 if (f // 4) & 1 else 0
    C.draw_princess(img, px, 150 - bob, phase=(f // 3) & 1, arms=(f // 6) & 1)
    # drifting birds
    for (bx, by, ph) in [(260 - f, 40, 0), (280 - f, 34, 1), (300 - f, 46, 0)]:
        if 0 <= bx < W:
            A.line(img, bx, by, bx + 3, by - 2, sc(IDX["DARK"][0], 2))
            A.line(img, bx + 3, by - 2, bx + 6, by, sc(IDX["DARK"][0], 2))
    draw_petals(img, f, 6, 11, top=16, bot=168)


def scene_B(img, f, bg):
    img[:] = bg
    C.draw_princess(img, 150, 150, phase=0, arms=1 if f > 26 else 0)
    wx = 238
    if f < 12:
        t = f / 12.0
        magic_column(img, wx, int(150 - 120 * t), 152, int(2 + 10 * t), t)
        sparkles(img, wx, 150, 4 + 20 * t, 6, f)
    elif f < 20:
        magic_column(img, wx, 30, 152, 10, 1.0)
        C.draw_wizard(img, wx, 150, raise_arm=0)
        r = 20 - (20 - f)
        A.disc(img, wx, 118, 14, sc(MAGIC, 4))
        sparkles(img, wx, 118, 22, 10, f)
    else:
        aura = 1 + (f % 8 // 4)
        C.draw_wizard(img, wx, 150, raise_arm=6)
        for rr in range(12, 6, -1):
            pass
        sparkles(img, wx + 22, 104, 6, 4, f)
        A.disc(img, wx + 22, 104, 4 + (f & 1), sc(MAGIC, 4))
        # dark aura ground runes
        for i in range(3):
            A.hband(img, 152, wx - 14 + (f % 6) + i * 9, wx - 12 + (f % 6) + i * 9,
                    sc(MAGIC, 2))


def scene_C(img, f, bg):
    img[:] = bg
    # wizard steady
    C.draw_wizard(img, 238, 150, raise_arm=6)
    # two dragonmen swoop down
    t = min(1.0, f / 22.0)
    for (gx, gy0, fl) in [(132, -24, False), (170, -40, True)]:
        gy = int(gy0 + (150 - gy0) * t)
        C.draw_dragonman(img, gx, gy, phase=(f // 2) & 1, flip=fl,
                         grab=1 if f > 34 else 0)
    if f > 30:
        # princess grabbed: arms up, lifted a little
        lift = int(min(14, (f - 30) * 0.7))
        C.draw_princess(img, 151, 150 - lift, phase=0, arms=2)
    else:
        C.draw_princess(img, 151, 150, phase=0, arms=1)
    # fire dragon swoops in from top-right
    if f > 24:
        tt = min(1.0, (f - 24) / 24.0)
        dx = int(320 + (210 - 320) * tt)
        dy = int(-40 + (150 - -40) * tt)
        fire = 4 + (f % 4) * 2 if f > 44 else 0
        C.draw_dragon(img, dx, dy, phase=(f // 3) & 1, firelen=fire)


def scene_D(img, f, bg):
    img[:] = bg
    t = f / (SCENE_D - 1)
    # dragon lifts off and exits top-right
    dx = int(210 + (330 - 210) * t)
    dy = int(150 + (-70 - 150) * (t ** 0.85))
    fire = max(0, 8 - int(t * 10))
    C.draw_dragon(img, dx, dy, phase=(f // 2) & 1, firelen=fire)
    # princess riding on the dragon's back
    C.draw_princess(img, dx - 4, dy - 30, phase=0, arms=2)
    # dragonmen on the wings
    C.draw_dragonman(img, dx - 26, dy - 24, phase=(f // 2) & 1, flip=True, grab=1)
    C.draw_dragonman(img, dx + 18, dy - 30, phase=((f + 1) // 2) & 1, grab=1)
    # hero bursts in from the left, too late
    ht = min(1.0, (f - 8) / 40.0) if f > 8 else -1
    if ht >= 0:
        hx = int(-16 + (86 + 16) * ht)
        reach = 1 if f > 40 else 0
        bob = 3 if (f // 2) & 1 else 0
        C.draw_hero(img, hx, 156 - bob, phase=(f // 2) & 1, sword_up=reach)
        if f > 46:
            # reaching hand up
            A.line(img, hx + 8, 122 - bob, hx + 12, 108 - bob, C.H_SKIN)
            A.line(img, hx + 12, 108 - bob, hx + 13, 104 - bob, C.H_SKIN)


def scene_E(img, f, bg, title):
    img[:] = bg
    t = min(1.0, f / 44.0)
    ty = int(H + 20 + (66 - (H + 20)) * (1 - (1 - t) ** 3))
    stamp_keyed(img, title, (W - title.shape[1]) // 2, ty)
    # sparkles around title
    if f > 20:
        sparkles(img, 160, ty + 26, 150, 5, f)
    draw_petals(img, f, 14, 22, top=8, bot=192)
    # small flourish line under title once settled
    if t >= 1.0:
        yy = ty + title.shape[1]  # not used
        A.hband(img, ty + title.shape[0] + 6, 60, 260, sc(GOLD, 4))
        A.hband(img, ty + title.shape[0] + 7, 90, 230, sc(GOLD, 2))


def render_all(outdir="/mnt/disk3/work/21434/temp/princess_rescue_dos/build"):
    bg = build_castle_bg()
    bge = build_title_bg()
    title = make_title("無名英雄救公主")
    np.save(outdir + "/title.npy", title)
    frames = []
    img = A.new_img()
    for f in range(SCENE_A):
        scene_A(img, f, bg); frames.append(img.copy())
    for f in range(SCENE_B):
        scene_B(img, f, bg); frames.append(img.copy())
    for f in range(SCENE_C):
        scene_C(img, f, bg); frames.append(img.copy())
    for f in range(SCENE_D):
        scene_D(img, f, bg); frames.append(img.copy())
    for f in range(SCENE_E):
        scene_E(img, f, bge, title); frames.append(img.copy())
    arr = np.stack(frames, 0)
    np.save(outdir + "/frames.npy", arr)
    # samples
    samples = [8, 40, SCENE_A + 6, SCENE_A + 30,
               SCENE_A + SCENE_B + 8, SCENE_A + SCENE_B + 40,
               SCENE_A + SCENE_B + SCENE_C + 20,
               SCENE_A + SCENE_B + SCENE_C + 60,
               SCENE_A + SCENE_B + SCENE_C + SCENE_D + 24,
               SCENE_A + SCENE_B + SCENE_C + SCENE_D + 60,
               TOTAL - 6]
    for i in samples:
        A.save(arr[i], f"{outdir}/f{i:03d}.png", 1)
    print("frames:", arr.shape, "samples saved")
    return arr


if __name__ == "__main__":
    render_all()
