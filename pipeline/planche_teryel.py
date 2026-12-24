"""media/teryel/mouvements.png: ten of her forty movements, one picture each, taken with the delivered body, dress and hair.

usage: planche_teryel.py        (needs build/teryel_v3.blend; each movement is its own process, so memory stays low)
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "build/planche"); RES = (520, 780)
POSES = (("attente", 2.0, 18, 4.6, 1.0, "attente"), ("ecoute", 3.4, 25, 4.6, 1.0, "écoute"), ("traque", 1.0, 40, 4.6, .95, "traque"), ("cherche", 4.2, 25, 4.6, .9, "cherche"), ("quatre_pattes", .4, 55, 4.2, .55, "à quatre pattes"),
         ("cri", 2.0, 20, 4.2, 1.1, "cri"), ("saisie", .9, 15, 3.6, 1.1, "saisie"), ("se_deplie", 4.0, 30, 4.6, .9, "se déplie"), ("tissage_vu", 6.5, 30, 3.8, .7, "tisse, et t'a vu"), ("berce", 2.5, 25, 3.8, .7, "berce"))


def prendre(k):
    nom, t, a, d, h, _ = POSES[k]; f = os.path.join(D, "%02d.png" % k)
    if not os.path.exists(f):
        subprocess.run([sys.executable, os.path.join(ROOT, "pipeline/teryel_v3.py"), "planche", f, nom, str(t), str(a)], env=dict(os.environ, RES="%dx%d" % RES, SPP="36", HAUT=str(h), DIST=str(d)), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
    return f


if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(D, exist_ok=True); o = Image.new("RGB", (RES[0] * 5, RES[1] * 2))
    for k in range(len(POSES)):
        m = Image.open(prendre(k)).convert("RGB"); ImageDraw.Draw(m).text((16, RES[1] - 40), POSES[k][5], fill=(214, 208, 196), font=ImageFont.load_default(22)); o.paste(m, (k % 5 * RES[0], k // 5 * RES[1])); print(POSES[k][0], flush=True)
    o.save(os.path.join(ROOT, "media/teryel/mouvements.png")); print("FINI")
