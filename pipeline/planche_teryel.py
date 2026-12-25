"""media/teryel/mouvements.png: ten of her forty-five movements, fourth version, one picture each, taken with the delivered body, dress and hair.

usage: planche_teryel.py        (needs build/v4, see teryel_v4.py; each movement is its own process, so memory stays low)
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "build/v4/planche"); RES = (520, 780)
POSES = (("attente", 2.0, 18, 3.25, .92, "attente"), ("ecoute", 3.4, 25, 3.25, .92, "écoute"), ("traque", 1.0, 40, 3.3, .74, "traque", -.24), ("cherche", 4.2, 25, 3.4, .84, "cherche", -.26), ("quatre_pattes", .4, 55, 3.3, .52, "à quatre pattes", -.46),
         ("cri", 2.0, 20, 3.3, .78, "cri"), ("saisie", .9, 15, 3.4, .92, "saisie"), ("se_deplie", 4.0, 30, 2.8, .56, "se déplie"), ("tissage_vu", 8.6, 198, 3.0, .66, "tisse, et t'a vu"), ("berce", 2.5, 25, 3.25, .92, "berce"))


def prendre(k):
    nom, t, a, d, h, _, *c = POSES[k]; f = os.path.join(D, "%02d.png" % k)
    if not os.path.exists(f):
        subprocess.run([sys.executable, os.path.join(ROOT, "pipeline/teryel_v4.py"), "planche", f, nom, str(t), str(a)], env=dict(os.environ, TERYEL="4", RES="%dx%d" % RES, SPP="36", HAUT=str(h), DIST=str(d), COTE=str(c[0] if c else 0)), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
    return f


if __name__ == "__main__":
    if len(sys.argv) > 1:                                                      # planche_teryel.py 0,3,6 : only those pictures, to share the work
        os.makedirs(D, exist_ok=True); [prendre(int(k)) for k in sys.argv[1].split(",")]; sys.exit()
    from PIL import Image, ImageDraw, ImageFont
    try:
        POLICE = ImageFont.truetype("DejaVuSans.ttf", 24)                       # captions of this sheet only: nothing of it goes into the game
    except OSError:
        POLICE = ImageFont.load_default(24)
    os.makedirs(D, exist_ok=True); o = Image.new("RGB", (RES[0] * 5, RES[1] * 2))
    for k in range(len(POSES)):
        m = Image.open(prendre(k)).convert("RGB"); m.paste(m.crop((0, 24, RES[0], 48)), (0, 0)); ImageDraw.Draw(m).text((18, RES[1] - 44), POSES[k][5], fill=(224, 216, 200), font=POLICE); o.paste(m, (k % 5 * RES[0], k // 5 * RES[1])); print(POSES[k][0], flush=True)
    o.save(os.path.join(ROOT, "media/teryel/mouvements.png")); print("FINI")
