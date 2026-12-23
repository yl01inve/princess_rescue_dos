"""chars.py - character sprites drawn directly onto a scene image."""
import numpy as np
import artlib as A
from artlib import IDX

SKY = IDX["SKY"][0]
ST = STONE = IDX["STONE"][0]
RF = IDX["ROOF"][0]
GR = IDX["GRASS"][0]
PA = IDX["PATH"][0]
TR = TRUNK = IDX["TRUNK"][0]
LF = IDX["LEAF"][0]
SKIN = IDX["SKIN"][0]
HAIR = IDX["HAIR"][0]
DRESS = IDX["DRESS"][0]
PINK = IDX["PINK"][0]
WROBE = IDX["WROBE"][0]
MAGIC = IDX["MAGIC"][0]
SCALE = IDX["SCALE"][0]
DRAGON = IDX["DRAGON"][0]
BELLY = IDX["BELLY"][0]
FIRE = IDX["FIRE"][0]
STEEL = IDX["STEEL"][0]
CAPE = IDX["CAPE"][0]
GOLD = IDX["GOLD"][0]
BLACK = IDX["BLACK"][0]
WHITE = IDX["WHITE"][0]

# ---- princess ----
P_SKIN = SKIN + 2
P_HAIR = HAIR + 3
P_HAIR_D = HAIR + 1
P_GOWN = DRESS + 4
P_GOWN_M = DRESS + 2
P_GOWN_L = DRESS + 1
P_HEM = PINK + 2
P_CROWN = GOLD + 6
P_IRIS = IDX["IRIS"][0]
P_EYEW = IDX["EYEW"][0]
P_SAKU = IDX["SAKURA"][0]


def draw_princess(img, x, gy, phase=0, flip=False, arms=0, sitting=False):
    """日系 style: big-head girl, large iris eyes, bangs, side locks, ribbon,
    layered gown."""
    s = -1 if flip else 1
    # long flowing back hair
    A.poly(img, [(x - 7, gy - 50), (x + 7, gy - 50), (x + 10, gy - 30),
                 (x + 6, gy - 14), (x - 6, gy - 14), (x - 10, gy - 30)], P_HAIR_D)
    A.poly(img, [(x - 1, gy - 50), (x + 7, gy - 50), (x + 8, gy - 28),
                 (x + 4, gy - 15), (x + 1, gy - 18), (x - 2, gy - 30)], P_HAIR)
    # gown, two tiers
    A.poly(img, [(x - 5, gy - 32), (x + 5, gy - 32),
                 (x + 13, gy - 1), (x - 13, gy - 1)], P_GOWN_M)
    A.poly(img, [(x - 5, gy - 17), (x + 5, gy - 17),
                 (x + 13, gy - 1), (x - 13, gy - 1)], P_GOWN)
    A.poly(img, [(x + 2, gy - 32), (x + 5, gy - 32),
                 (x + 13, gy - 1), (x + 4, gy - 1)], P_GOWN_L)
    A.hband(img, gy - 1, x - 13, x + 13, P_HEM)
    A.hband(img, gy - 2, x - 12, x + 12, P_HEM)
    A.hband(img, gy - 17, x - 6, x + 6, P_HEM)
    # bodice
    A.poly(img, [(x - 4, gy - 38), (x + 4, gy - 38),
                 (x + 5, gy - 30), (x - 5, gy - 30)], P_GOWN)
    A.hband(img, gy - 38, x - 4, x + 4, P_HEM)
    # puffed sleeves + arms
    A.ellipse(img, x - 5, gy - 36, 3, 3, P_GOWN)
    A.ellipse(img, x + 5, gy - 36, 3, 3, P_GOWN)
    A.line(img, x - 6, gy - 34, x - 8, gy - 26 + arms, P_SKIN)
    A.line(img, x + 6, gy - 34, x + 8, gy - 26 - arms, P_SKIN)
    # head (larger, anime)
    A.ellipse(img, x, gy - 46, 6, 7, P_SKIN)
    # hair: top, bangs with tips, side locks
    A.ellipse(img, x, gy - 52, 7, 4, P_HAIR)
    A.hband(img, gy - 50, x - 7, x + 7, P_HAIR)
    A.poly(img, [(x - 7, gy - 50), (x + 7, gy - 50), (x + 5, gy - 45),
                 (x + 1, gy - 48), (x - 3, gy - 45), (x - 5, gy - 48),
                 (x - 7, gy - 46)], P_HAIR)
    A.line(img, x - 6, gy - 50, x - 8, gy - 30, P_HAIR)
    A.line(img, x + 6, gy - 50, x + 8, gy - 30, P_HAIR)
    # ribbon
    A.hband(img, gy - 55, x + 3, x + 7, P_SAKU + 3)
    A.pset(img, x + 8, gy - 55, P_SAKU + 2)
    A.pset(img, x + 2, gy - 55, P_SAKU + 2)
    # anime eyes: white + iris + glint
    for ex in (x - 4, x + 2):
        A.rect(img, ex, gy - 48, ex + 1, gy - 46, P_EYEW + 2)
        A.rect(img, ex, gy - 47, ex + 1, gy - 46, P_IRIS + 2)
        A.pset(img, ex, gy - 48, WHITE)
    A.hband(img, gy - 50, x - 5, x - 3, P_HAIR_D)
    A.hband(img, gy - 50, x + 3, x + 5, P_HAIR_D)
    A.pset(img, x, gy - 43, PINK + 1)
    return


# ---- wizard ----
W_ROBE = WROBE + 3
W_ROBE_D = WROBE + 1
W_ROBE_L = WROBE + 5
W_TRIM = GOLD + 5
W_ORB = MAGIC + 3
W_EYE = FIRE + 6
W_STAFF = TRUNK + 2


def draw_wizard(img, x, gy, phase=0, raise_arm=0):
    A.poly(img, [(x - 4, gy - 40), (x + 4, gy - 40),
                 (x + 12, gy - 1), (x - 12, gy - 1)], W_ROBE)
    A.poly(img, [(x + 1, gy - 40), (x + 4, gy - 40),
                 (x + 12, gy - 1), (x + 3, gy - 1)], W_ROBE_L)
    A.poly(img, [(x - 4, gy - 40), (x - 1, gy - 40),
                 (x - 3, gy - 1), (x - 12, gy - 1)], W_ROBE_D)
    # robe trim
    A.hband(img, gy - 1, x - 12, x + 12, W_TRIM)
    # hood / head
    A.ellipse(img, x, gy - 44, 6, 6, W_ROBE)
    A.ellipse(img, x, gy - 43, 4, 4, (WROBE + 0))
    # glowing eyes
    A.pset(img, x - 2, gy - 45, W_EYE)
    A.pset(img, x + 2, gy - 45, W_EYE)
    A.pset(img, x - 2, gy - 44, FIRE + 5)
    A.pset(img, x + 2, gy - 44, FIRE + 5)
    # tall pointed hat
    A.poly(img, [(x - 8, gy - 48), (x + 8, gy - 48),
                 (x + 2, gy - 70), (x - 1, gy - 70)], W_ROBE)
    A.poly(img, [(x - 8, gy - 48), (x - 1, gy - 48),
                 (x - 1, gy - 70), (x + 2, gy - 70), (x + 1, gy - 48)], W_ROBE_D)
    A.hband(img, gy - 48, x - 9, x + 9, W_TRIM)
    # staff
    sx = x + 12
    sy = gy - 8 - raise_arm * 2
    A.line(img, sx, gy, sx, gy - 44 - raise_arm, W_STAFF)
    A.disc(img, sx, gy - 46 - raise_arm, 4, W_ORB)
    A.disc(img, sx, gy - 46 - raise_arm, 2, MAGIC + 4)


# ---- dragon-man ----
G_SCALE = SCALE + 4
G_SCALE_M = SCALE + 3
G_SCALE_D = SCALE + 1
G_BELLY = BELLY + 1
G_WING = SCALE + 2
G_EYE = FIRE + 4
G_HORN = STONE + 5


def draw_dragonman(img, x, gy, phase=0, flip=False, grab=0):
    s = -1 if flip else 1
    # wings behind
    w = 10 + 6 * (phase & 1)
    A.poly(img, [(x + s * 2, gy - 30), (x + s * (2 + w), gy - 40),
                 (x + s * (6 + w), gy - 26), (x + s * 4, gy - 18)], G_WING)
    A.poly(img, [(x + s * 2, gy - 28), (x + s * (2 + w), gy - 38),
                 (x + s * (5 + w), gy - 26), (x + s * 3, gy - 20)], G_SCALE_D)
    # legs
    A.line(img, x - 3, gy - 12, x - 4, gy, G_SCALE_M)
    A.line(img, x + 3, gy - 12, x + 4, gy, G_SCALE_M)
    A.hband(img, gy, x - 6, x - 2, G_SCALE_D)
    A.hband(img, gy, x + 2, x + 6, G_SCALE_D)
    # torso
    A.poly(img, [(x - 6, gy - 30), (x + 6, gy - 30),
                 (x + 5, gy - 11), (x - 5, gy - 11)], G_SCALE_M)
    A.poly(img, [(x - 1, gy - 30), (x + 6, gy - 30),
                 (x + 5, gy - 11), (x - 1, gy - 11)], G_SCALE)
    A.hband(img, gy - 20, x - 4, x + 4, G_BELLY)
    # arms reaching (grabbing)
    A.line(img, x + s * 5, gy - 27, x + s * (10 + grab * 4), gy - 22 - grab * 2,
           G_SCALE_M)
    A.line(img, x - s * 5, gy - 27, x - s * (9 + grab * 3), gy - 20,
           G_SCALE_M)
    # head
    A.ellipse(img, x, gy - 35, 6, 6, G_SCALE)
    A.poly(img, [(x + s * 3, gy - 34), (x + s * 10, gy - 33),
                 (x + s * 10, gy - 28), (x + s * 3, gy - 29)], G_SCALE)  # snout
    A.pset(img, x - 2, gy - 36, G_EYE)
    A.pset(img, x + 2, gy - 36, G_EYE)
    # horns
    A.line(img, x - 4, gy - 40, x - 6, gy - 45, G_HORN)
    A.line(img, x + 4, gy - 40, x + 6, gy - 45, G_HORN)
    # tail
    A.line(img, x - s * 4, gy - 14, x - s * 14, gy - 6, G_SCALE_M)
    return


# ---- dragon ----
D_BODY = DRAGON + 4
D_BODY_H = DRAGON + 6
D_BODY_D = DRAGON + 1
D_WING = DRAGON + 0
D_WINGM = DRAGON + 2
D_BELLY = BELLY + 1
D_HORN = STONE + 4


def draw_dragon(img, x, gy, phase=0, firelen=0, scale=1.0):
    """Big fire dragon, side view, wings up/down by phase."""
    f = phase & 1
    # tail
    A.poly(img, [(x - 24, gy - 30), (x - 10, gy - 26),
                 (x - 10, gy - 18), (x - 40, gy - 6)], D_BODY_D)
    # body
    A.ellipse(img, x, gy - 26, 26, 15, D_BODY)
    A.ellipse(img, x + 2, gy - 30, 22, 10, D_BODY_H)
    # belly
    A.ellipse(img, x, gy - 18, 18, 6, D_BELLY)
    # neck + head
    A.poly(img, [(x + 16, gy - 30), (x + 24, gy - 34),
                 (x + 34, gy - 48), (x + 26, gy - 50)], D_BODY)
    A.ellipse(img, x + 34, gy - 52, 10, 8, D_BODY)
    A.poly(img, [(x + 40, gy - 52), (x + 56, gy - 50),
                 (x + 56, gy - 44), (x + 40, gy - 46)], D_BODY)  # snout
    A.pset(img, x + 34, gy - 54, FIRE + 5)
    # horns
    A.line(img, x + 30, gy - 58, x + 26, gy - 66, D_HORN)
    A.line(img, x + 36, gy - 58, x + 34, gy - 66, D_HORN)
    # wings
    wy = 6 if f else -4
    A.poly(img, [(x - 2, gy - 36), (x - 14, gy - 60 + wy),
                 (x + 6, gy - 56 + wy), (x + 14, gy - 40)], D_WING)
    A.poly(img, [(x - 2, gy - 34), (x - 10, gy - 58 + wy),
                 (x + 4, gy - 54 + wy), (x + 10, gy - 38)], D_WINGM)
    # legs
    A.line(img, x - 8, gy - 16, x - 10, gy - 2, D_BODY_D)
    A.line(img, x + 8, gy - 16, x + 10, gy - 2, D_BODY_D)
    A.hband(img, gy - 2, x - 14, x - 6, D_BODY_D)
    A.hband(img, gy - 2, x + 6, x + 14, D_BODY_D)
    A.pset(img, x + 36, gy - 52, FIRE + 7)
    # fire breath
    if firelen > 0:
        for i in range(firelen):
            xx = x + 58 + i * 2
            rr = max(1, (firelen - i))
            ci = FIRE + max(0, 7 - (i * 8 // max(1, firelen)))
            A.disc(img, xx, gy - 48 + (i % 3) - 1, rr, ci)
        A.disc(img, x + 56, gy - 49, 4, FIRE + 7)


# ---- hero ----
H_STEEL = STEEL + 4
H_STEEL_M = STEEL + 3
H_STEEL_D = STEEL + 1
H_CAPE = CAPE + 2
H_SKIN = SKIN + 2
H_GOLD = GOLD + 5


def draw_hero(img, x, gy, phase=0, flip=False, sword_up=0):
    s = -1 if flip else 1
    leg = 3 if (phase & 1) else -3
    # cape
    A.poly(img, [(x - s * 4, gy - 38), (x - s * 12, gy - 2),
                 (x - s * 4, gy - 10)], H_CAPE)
    # legs
    A.line(img, x - 3, gy - 16, x - 3 + leg, gy, H_STEEL_D)
    A.line(img, x + 3, gy - 16, x + 3 - leg, gy, H_STEEL_D)
    # torso armor
    A.poly(img, [(x - 6, gy - 34), (x + 6, gy - 34),
                 (x + 5, gy - 14), (x - 5, gy - 14)], H_STEEL)
    A.poly(img, [(x - 1, gy - 34), (x + 6, gy - 34),
                 (x + 5, gy - 14), (x - 1, gy - 14)], H_STEEL_M)
    A.hband(img, gy - 24, x - 5, x + 5, H_GOLD)
    # shield on far arm
    A.ellipse(img, x - s * 8, gy - 24, 5, 7, H_STEEL_M)
    A.ellipse(img, x - s * 8, gy - 24, 2, 3, H_GOLD)
    # head + helm
    A.ellipse(img, x, gy - 40, 5, 6, H_SKIN)
    A.poly(img, [(x - 6, gy - 40), (x + 6, gy - 40),
                 (x + 5, gy - 48), (x - 5, gy - 48)], H_STEEL)
    A.line(img, x, gy - 48, x, gy - 44, H_GOLD)
    A.pset(img, x + 2, gy - 41, BLACK)
    # sword arm
    sx = x + s * 6
    A.line(img, x + s * 5, gy - 33, sx, gy - 26, H_SKIN)
    if sword_up:
        A.line(img, sx, gy - 30, sx + s * 4, gy - 62, H_STEEL + 5)
        A.line(img, sx, gy - 28, sx, gy - 22, H_GOLD)
    else:
        A.line(img, sx, gy - 30, sx + s * 8, gy - 16, H_STEEL + 5)
        A.line(img, sx, gy - 30, sx, gy - 24, H_GOLD)


if __name__ == "__main__":
    img = A.new_img(0)
    # neutral background
    for y in range(200):
        A.hband(img, y, 0, 319, SKY + 8)
    draw_princess(img, 40, 150, phase=0)
    draw_princess(img, 70, 150, phase=1, arms=2)
    draw_wizard(img, 105, 150, phase=0)
    draw_wizard(img, 135, 150, phase=1, raise_arm=6)
    draw_dragonman(img, 175, 150, phase=0)
    draw_dragonman(img, 205, 150, phase=1, flip=True, grab=1)
    draw_hero(img, 240, 150, phase=0)
    draw_hero(img, 275, 150, phase=1, flip=True, sword_up=1)
    draw_dragon(img, 150, 90, phase=0, firelen=8)
    A.save(img, "/mnt/disk3/work/21434/temp/princess_rescue_dos/build/chars.png", 3)
    A.save(img, "/mnt/disk3/work/21434/temp/princess_rescue_dos/build/chars_n.png", 1)
    print("ok")
