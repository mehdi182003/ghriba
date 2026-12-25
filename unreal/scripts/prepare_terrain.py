"""The ground around the mill, out to the painted hills: without it the sky shows under the horizon, like a lake. Offline, before prepare_maison.py.

python unreal/scripts/prepare_terrain.py       writes build/unreal/terrain/<place>/terrain_<place>.glb and pieces.json, read by prepare_maison.py like the parts of a place
"""
import json, os
import numpy as np
from prepare_couloir import write_glb

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "build", "unreal", "terrain")
# centre and flat radius (metres, axes of the place), rectangles left low (under a floor), metres per repeat of the texture
PLACES = dict(moulin=dict(centre=(4.8, -.5), plat=9.5, bas=-.05, creux=[(.4, .4, 9.6, 5.6)], matiere="versant", repete=9.35))


def noise(x, y, size, seed):
    """Smooth value noise, one bump every `size` metres."""
    g = np.random.default_rng(seed).uniform(-1, 1, (64, 64)); u, v = x / size, y / size; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    q = lambda k, l: g[(i + k) % 64, (j + l) % 64]
    return (q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b


def ground(d, rings=70, turns=144, far=410.0):
    r = np.concatenate([[0], np.linspace(1.2, d["plat"] + 4, 14), np.geomspace(d["plat"] + 5, far, rings - 15)]); t = np.arange(turns + 1) * 2 * np.pi / turns
    R, T = np.meshgrid(r, t, indexing="ij"); x, y = d["centre"][0] + R * np.cos(T), d["centre"][1] + R * np.sin(T)
    away = np.clip((R - d["plat"]) / 25.0, 0, 1); away = away * away * (3 - 2 * away); far_ = np.clip((R - 60) / 200.0, 0, 1)
    z = d["bas"] - .12 * np.clip((R - d["plat"]) / 4.0, 0, 1) + away * (.9 * noise(x, y, 13, 1) + .35 * noise(x, y, 5, 2) - .8) + far_ * (3.0 * noise(x, y, 60, 3) - 2.5) * (R < far * .98)
    for a, b, c, e in d["creux"]:
        z = np.where((x > a) & (x < c) & (y > b) & (y < e), -1.5, z)
    P = np.stack([x, z, -y], -1)                                              # glTF: Y up, -Z forward
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(dv, du); L = np.linalg.norm(N, axis=-1, keepdims=True); N = np.where(L > 1e-9, N / np.maximum(L, 1e-9), (0, 1, 0)); N *= np.where(N[..., 1:2] < 0, -1, 1)
    n, m = len(r), turns + 1; i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"); q = (i * m + j).ravel(); F = np.concatenate([np.stack([q, q + m, q + m + 1], 1), np.stack([q, q + m + 1, q + 1], 1)])
    P, N, U = P.reshape(-1, 3), N.reshape(-1, 3), np.stack([x.ravel(), -y.ravel()], 1) / d["repete"]
    c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F[np.linalg.norm(c, axis=1) > 1e-7]; c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); down = c[:, 1] < 0; F[down] = F[down][:, ::-1]
    return dict(mat=d["matiere"], p=P.astype(np.float32), n=N.astype(np.float32), uv=U.astype(np.float32), f=F)


if __name__ == "__main__":
    for l, d in PLACES.items():
        os.makedirs(os.path.join(OUT, l), exist_ok=True); n = "terrain_" + l; q = ground(d); write_glb(os.path.join(OUT, l, n + ".glb"), n, [q], np.zeros(3, np.float32))
        json.dump({n: dict(objet=n, genre="fixe", origine=[0, 0, 0], axe=None, course=None, unite=None, masse=None, son="terre", note="sol autour du lieu")}, open(os.path.join(OUT, l, "pieces.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        print(l, len(q["f"]), "triangles, z %.2f to %.2f" % (q["p"][:, 1].min(), q["p"][:, 1].max()))
