import sys
import numpy as np
from PIL import Image

RAMP = " .:-=+*#%@"


def preview(path, cols=100, rows=50):
    im = Image.open(path).convert("L")
    w, h = im.size
    a = np.asarray(im, float)
    # block average
    ys = np.linspace(0, h, rows + 1).astype(int)
    xs = np.linspace(0, w, cols + 1).astype(int)
    out = []
    for j in range(rows):
        line = []
        for i in range(cols):
            block = a[ys[j]:ys[j + 1], xs[i]:xs[i + 1]]
            v = block.mean() if block.size else 0
            line.append(RAMP[min(len(RAMP) - 1, int(v / 256 * len(RAMP)))])
        out.append("".join(line))
    print("\n".join(out))


def colorhist(path):
    im = Image.open(path).convert("P")
    a = np.asarray(im)
    vals, counts = np.unique(a, return_counts=True)
    order = np.argsort(-counts)
    for k in order[:20]:
        print(f"idx {vals[k]:3d} : {counts[k]:6d}  ({100*counts[k]/a.size:.1f}%)")


def matmap(path, cols=120, rows=56):
    """Map each pixel to a material letter (for composition checking)."""
    import artlib as A
    IDX = A.IDX
    # letters chosen to be visually distinct
    letters = {
        "DARK": " ", "SKY": ".", "CLOUD": ",", "STONE": "#", "ROOF": "R",
        "GRASS": "'", "PATH": ":", "TRUNK": "t", "LEAF": "T", "WATER": "~",
        "SKIN": "s", "HAIR": "h", "DRESS": "d", "PINK": "p", "WROBE": "W",
        "MAGIC": "m", "SCALE": "G", "DRAGON": "D", "BELLY": "b", "FIRE": "F",
        "STEEL": "S", "CAPE": "C", "GOLD": "g", "PURPLE_SKIN": "z",
        "BLACK": "@", "WHITE": "O",
        "SAKURA": "k", "IRIS": "i", "EYEW": "e", "GLOW": "o",
    }
    img = np.asarray(Image.open(path).convert("P"))
    lut = np.array(["?"] * 256, dtype="<U1")
    for name, (start, n) in IDX.items():
        for i in range(start, start + n):
            lut[i] = letters.get(name, "?")
    # any unassigned -> use closest, mark '?'
    mapped = lut[img]
    h, w = img.shape
    ys = np.linspace(0, h, rows + 1).astype(int)
    xs = np.linspace(0, w, cols + 1).astype(int)
    for j in range(rows):
        line = []
        for i in range(cols):
            block = mapped[ys[j]:ys[j + 1], xs[i]:xs[i + 1]].ravel()
            # most common non-space char, prefer distinctive
            vals, cnt = np.unique(block, return_counts=True)
            # prefer a letter that is not background sky
            best = vals[np.argmax(cnt)]
            line.append(best)
        print("".join(line))


if __name__ == "__main__":
    if "--mat" in sys.argv:
        matmap(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 120,
               int(sys.argv[3]) if len(sys.argv) > 3 else 56)
    else:
        preview(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100,
                int(sys.argv[3]) if len(sys.argv) > 3 else 50)
    if "--hist" in sys.argv:
        print("---- hist ----")
        colorhist(sys.argv[1])
