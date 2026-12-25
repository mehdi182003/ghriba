"""The title, painted by script: earth-red brush strokes on lime, in the geometric manner of the wall paintings of the old house. Offline: python unreal/scripts/prepare_titre.py
Writes build/unreal/titre.png (2048 x 768, transparent). No font: every letter is a list of strokes."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W, H = 2048, 768
RNG = np.random.default_rng(1989)                                            # the year of the story

# one letter = strokes in a box 1 wide, 1 high, y down
def arc(cx, cy, rx, ry, a, b, n=26):
    t = np.radians(np.linspace(a, b, n)); return [(cx + rx * np.cos(u), cy + ry * np.sin(u)) for u in t]


LETTERS = [
    ("G", .92, [arc(.52, .5, .46, .5, -48, -318), [(.98, .56), (.60, .56)], [(.92, .56), (.92, .90)]]),
    ("H", .84, [[(.08, .0), (.10, 1.0)], [(.90, .02), (.88, 1.0)], [(.08, .50), (.90, .48)]]),
    ("R", .82, [[(.10, .0), (.10, 1.0)], [(.10, .03), (.55, .03)] + arc(.55, .27, .33, .24, -90, 90) + [(.10, .51)], [(.45, .51), (.94, 1.0)]]),
    ("I", .30, [[(.50, .0), (.50, 1.0)]]),
    ("B", .82, [[(.10, .0), (.10, 1.0)], [(.10, .03), (.50, .03)] + arc(.50, .25, .30, .22, -90, 90) + [(.10, .47)], [(.50, .47)] + arc(.52, .73, .36, .25, -90, 90) + [(.10, .98)]]),
    ("A", .96, [[(.50, .0), (.02, 1.0)], [(.50, .0), (.98, 1.0)], [(.20, .66), (.80, .66)]]),
]


def noise(sx, sy, amp=1.0):
    n = gaussian_filter(RNG.standard_normal((H, W)), (sy, sx), mode="wrap"); return amp * n / n.std()


def stroke(cover, along, pts, width, press=(.9, 1.12)):
    """Distance to a polyline, thinner where the brush starts and leaves; keeps how far along the stroke each pixel is."""
    p = np.array(pts, float); seg = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]; total = s[-1]
    x0, y0 = (p.min(0) - width * 1.6).astype(int).clip(0); x1, y1 = (p.max(0) + width * 1.6).astype(int); x1, y1 = min(x1, W), min(y1, H)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float); best = np.full(xx.shape, 1e9); where = np.zeros(xx.shape); side = np.zeros(xx.shape)
    for i in range(len(p) - 1):
        a, d = p[i], p[i + 1] - p[i]; L2 = max(d @ d, 1e-6); t = (((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / L2).clip(0, 1); dx, dy = xx - a[0] - t * d[0], yy - a[1] - t * d[1]; q = np.hypot(dx, dy); m = q < best
        best[m] = q[m]; where[m] = (s[i] + t * seg[i])[m]; side[m] = ((dx * -d[1] + dy * d[0]) / np.sqrt(L2))[m]
    u = where / total; half = width / 2 * (press[0] + (press[1] - press[0]) * u) * np.minimum(1, .70 + 4 * u) * (1 - .22 * np.clip(u - .7, 0, 1) / .3)
    best = best + WOBBLE[y0:y1, x0:x1]
    # hairs of the brush: lines that follow the stroke and open where the paint runs out
    hairs = np.interp((side / width + .5).ravel() * 90, np.arange(-20, 111), gaussian_filter(RNG.standard_normal(131), .7)).reshape(side.shape); dry = (u ** 2.2) * 1.15 + .10
    c = ((half - best) / 2.2 + .5).clip(0, 1) * (1 - (((hairs - .25 + .55 * PATCH[y0:y1, x0:x1]) * dry * 2.1).clip(0, 1)))
    cover[y0:y1, x0:x1] = np.maximum(cover[y0:y1, x0:x1], c); along[y0:y1, x0:x1] = np.maximum(along[y0:y1, x0:x1], c * (.72 + .28 * hairs.clip(-1, 1)))


WOBBLE = noise(9, 9, 1.5) + noise(2.2, 2.2, .9)
PATCH = noise(26, 14)


def main():
    cover, tone = np.zeros((H, W)), np.zeros((H, W)); high, gap, top = 330, 78, 120
    total = sum(w for _, w, _ in LETTERS) * high * .92 + gap * (len(LETTERS) - 1); x = (W - total) / 2
    for name, w, strokes in LETTERS:
        wide = w * high * .92
        for st in strokes:
            stroke(cover, tone, [(x + a * wide, top + b * high + 3 * np.sin(5 * a + 7 * b)) for a, b in st], 38)
        x += wide + gap
    # the frieze under the name: lozenges with a point inside, between two lines, like the band of the old house
    y, n, left = 590, 17, (W - total) / 2; step = total / n; line, dots = np.zeros((H, W)), np.zeros((H, W))
    for dy in (-44, 44):
        stroke(line, dots, [(left, y + dy), (left + total / 2, y + dy + 2), (left + total, y + dy - 1)], 7, (1, 1))
    for i in range(n):
        cx = left + (i + .5) * step; h, v = step * .5, 32
        stroke(line, dots, [(cx - h, y), (cx, y - v), (cx + h, y), (cx, y + v), (cx - h, y)], 8, (1, 1)); stroke(line, dots, [(cx - 5, y), (cx + 5, y)], 15, (1, 1))
    fade = np.clip(1 - (np.abs(np.arange(W) - W / 2) / (total / 2)) ** 6, 0, 1)[None, :]; line = line * fade * .82
    a = np.maximum(cover, line); worn = (1 - (noise(3.2, 3.2) * .5 + PATCH * .45 - 1.05).clip(0, 1)); a = a * worn
    red, light = np.array([.40, .095, .050]), np.array([.60, .20, .105]); t = (tone + .16 * noise(40, 40)).clip(0, 1)[..., None]
    rgb = red * (1 - t * .55) + light * t * .55; rgb = rgb * (.90 + .10 * (.45 * noise(1.2, 1.2) + noise(7, 7))[..., None]).clip(.6, 1.2)
    ochre = np.array([.72, .50, .28]); k = ((line > cover) * 1.0)[..., None]; rgb = rgb * (1 - k) + ochre * rgb.mean(-1, keepdims=True) * 2.7 * k
    out = np.dstack([rgb.clip(0, 1), a.clip(0, 1)]); p = os.path.join(ROOT, "build/unreal/titre.png"); os.makedirs(os.path.dirname(p), exist_ok=True)
    im = Image.fromarray((out * 255 + .5).astype("uint8")); im.save(p); bg = Image.new("RGBA", im.size, (0, 0, 0, 255)); bg.alpha_composite(im); bg.convert("RGB").save(p[:-4] + "_noir.jpg", quality=92); print(p)


if __name__ == "__main__":
    main()
