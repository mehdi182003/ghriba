"""A small print shop: labels drawn one ink at a time, then pulled with the faults of a provincial press (inks out of register, thin or greasy patches, coarse screens). Lettering: arabe.py and lettres.py; nothing comes from a font.

e = Etiquette(w, h, paper, graine); a = e.encre(colour, opaque); a.ar(...), a.fr(...), a.rect(...) ...; e.tirage() -> picture (h, w, 3).
Coordinates are pixels of the finished label, y down.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import arabe, lettres

PI = math.pi
for c_, b_, t_ in (("Â", "A", [[(.21, 1.12), (.35, 1.26), (.49, 1.12)]]), ("Î", "I", [[(-.14, 1.12), (0, 1.26), (.14, 1.12)]]), ("Ô", "O", [[(.20, 1.12), (.34, 1.26), (.48, 1.12)]]), ("Ç", "C", [[(.36, 0), (.32, -.12), (.42, -.18), (.36, -.27), (.24, -.26)]])):
    lettres.LETTRES.setdefault(c_, (lettres.LETTRES[b_][0], lettres.LETTRES[b_][1] + t_))
lettres.LETTRES.setdefault("°", (.24, [[(.12 + .12 * math.cos(q * PI / 6), .86 + .12 * math.sin(q * PI / 6)) for q in range(13)]]))


class Encre:
    def __init__(s, e, col, op, dec):
        s.e, s.col, s.op, s.dec, s.k = e, np.array(col, np.float32) / 255, op, dec, e.k; s.im = Image.new("L", (e.w * e.k, e.h * e.k), 0); s.d = ImageDraw.Draw(s.im); s.f = 255

    def blanc(s):
        """What follows is left out of the ink (knocked out) instead of printed; plein() goes back."""
        s.f = 0; return s

    def plein(s):
        s.f = 255; return s

    def _(s, *p):
        return [a * s.k for a in p]

    def rect(s, x0, y0, x1, y1, r=0, e=0):
        q = s._(x0, y0, x1, y1); o = dict(outline=s.f, width=max(1, round(e * s.k))) if e else dict(fill=s.f); s.d.rounded_rectangle(q, r * s.k, **o) if r else s.d.rectangle(q, **o); return s

    def rond(s, x, y, rx, ry=None, e=0):
        ry = ry or rx; q = s._(x - rx, y - ry, x + rx, y + ry); s.d.ellipse(q, **(dict(outline=s.f, width=max(1, round(e * s.k))) if e else dict(fill=s.f))); return s

    def poly(s, P):
        s.d.polygon([(a * s.k, b * s.k) for a, b in P], fill=s.f); return s

    def ligne(s, P, e, bouts=False):
        P = [(a * s.k, b * s.k) for a, b in P]; w = max(1, round(e * s.k)); s.d.line(P, fill=s.f, width=w, joint="curve")
        if bouts:
            for a, b in (P[0], P[-1]):
                s.d.ellipse((a - w / 2, b - w / 2, a + w / 2, b + w / 2), fill=s.f)
        return s

    def ar(s, t, x, y, h, gras=.62, **o):
        """Arabic, y = foot of the letters, h = height of the alif."""
        S, P, L = arabe.traits(t, o.get("tire", 0), o.get("mot", 1.9), etire=o.get("etire", 1)); u = h / 3.2; ys = [b for q in S for _, b in q] + [b for _, b in P]; x1 = x + dict(centre=L / 2, droite=0, gauche=L)[o.get("cote", "centre")] * u; s.e.boites.append((t, x1 - L * u, y - max(ys) * u, x1, y - min(ys) * u))
        s.long = arabe.poser(s.d, t, x * s.k, y * s.k, h * s.k, gras=gras, fill=s.f, **o) / s.k; return s

    def ar_dans(s, t, x, y, l, h, **o):
        """Same, h reduced if the line is longer than l."""
        L = arabe.largeur(t, h, **{k: v for k, v in o.items() if k in ("tire", "mot", "etire")}); return s.ar(t, x, y, h * min(1, l / L), **o)

    def fr(s, t, x, y, h, gras=.15, style="baton", etroit=1.0, esp=.24, cote="centre", pente=0.0):
        """Capitals. style: baton, slab (square serifs), didot (thick and thin), rond (round ends)."""
        esp += gras * .9 if style in ("slab", "didot") else max(0, gras - .16); k = s.k; L = lettres.largeur(t, esp) * h * etroit; x0 = x - dict(centre=L / 2, gauche=0, droite=L)[cote]; w = gras * h * k; s.long = L; s.e.boites.append((t, x0, y - h, x0 + L, y))
        for q in lettres.traits(t, 0, 0, h, esp, False, etroit):
            P = [((x0 + a + b * pente) * k, (y - b) * k) for a, b in q]
            if style == "didot":
                e = max(1, round(w * .22))
                for (a, b), (c, d) in zip(P, P[1:]):
                    s.d.polygon([(a - w / 2, b), (a + w / 2, b), (c + w / 2, d), (c - w / 2, d)], fill=s.f); s.d.line([(a, b), (c, d)], fill=s.f, width=e)
            else:
                s.d.line(P, fill=s.f, width=max(1, round(w)), joint="curve")
                if style == "rond":
                    for a, b in P:
                        s.d.ellipse((a - w / 2, b - w / 2, a + w / 2, b + w / 2), fill=s.f)
            if style in ("slab", "didot") and math.hypot(q[0][0] - q[-1][0], q[0][1] - q[-1][1]) > h * .3:
                for (a, b), (c, d) in ((q[0], q[1]), (q[-1], q[-2])):          # serifs, where an upright ends on a line
                    if min(abs(b), abs(b - h)) < h * .02 and abs(d - b) > abs(c - a) * .9:
                        l, z = h * (.17 if style == "slab" else .15), h * (.12 if style == "slab" else .035); m = 1 if b < h / 2 else -1; X, Y = (x0 + a + b * pente) * k, (y - b) * k; s.d.rectangle((X - l * k, Y - (z * k if m > 0 else 0), X + l * k, Y + (0 if m > 0 else z * k)), fill=s.f)
        return s

    def fr_dans(s, t, x, y, l, h, **o):
        et, esp, g_ = o.get("etroit", 1), o.get("esp", .24), o.get("gras", .15); esp += g_ * .9 if o.get("style") in ("slab", "didot") else max(0, g_ - .16); L = lettres.largeur(t, esp) * h * et; o["etroit"] = et * min(1, l / L); return s.fr(t, x, y, h, **o)

    def trame(s, G, x, y, pas=3.2, ang=45, doux=.10):
        """Halftone: G grey levels 0..1 (1 = full ink) at the size of the label patch, laid with its corner in x, y."""
        h, w = G.shape; k = s.k; g = np.asarray(Image.fromarray((np.clip(G, 0, 1) * 255).astype(np.uint8)).resize((w * k, h * k), Image.BICUBIC), np.float32) / 255; Y, X = np.mgrid[0:h * k, 0:w * k].astype(np.float32); a = math.radians(ang); f = 2 * PI / (pas * k); c = (np.cos((X * math.cos(a) + Y * math.sin(a)) * f) + np.cos((Y * math.cos(a) - X * math.sin(a)) * f)) / 4 + .5
        m = np.clip((g - c) / doux * .5 + .5, 0, 1) * (g > .02); x, y = int(x * k), int(y * k); H, W = s.e.h * k, s.e.w * k; A = np.asarray(s.im).copy(); y1, x1 = min(H, y + h * k), min(W, x + w * k); A[y:y1, x:x1] = np.maximum(A[y:y1, x:x1], (m * 255).astype(np.uint8)[:y1 - y, :x1 - x]); s.im.paste(Image.fromarray(A)); return s


class Etiquette:
    def __init__(s, w, h, papier=(206, 198, 176), graine=1, k=3, calage=1.0):
        s.w, s.h, s.k, s.g, s.papier, s.encres, s.calage, s.boites = int(w), int(h), k, graine, papier, [], calage, []; s.r = np.random.default_rng(graine)

    def encre(s, col, op=.95, dec=None):
        dec = dec if dec is not None else (s.r.normal(0, .55, 2) * s.calage if s.encres else (0, 0)); a = Encre(s, col, op, dec); s.encres.append(a); return a

    def controle(s, m=1.5):
        """Lines of text that touch each other or leave the label."""
        B = s.boites; out = [(a[0], "dehors") for a in B if a[1] < 0 or a[2] < 0 or a[3] > s.w or a[4] > s.h]
        for i, a in enumerate(B):
            out += [(a[0], b[0]) for b in B[i + 1:] if min(a[3], b[3]) - max(a[1], b[1]) > m and min(a[4], b[4]) - max(a[2], b[2]) > m]
        return out

    def tirage(s, usure=.5):
        if len(s.boites) < 200 and s.controle():
            print("   chevauche :", s.controle()[:12])
        r = np.random.default_rng(s.g + 991); C = np.broadcast_to(np.array(s.papier, np.float32) / 255, (s.h, s.w, 3)).copy(); bruit = lambda e: ndi.gaussian_filter(r.standard_normal((s.h, s.w)).astype(np.float32), e, mode="wrap"); norme = lambda a: (a - a.mean()) / (a.std() + 1e-9); fi = norme(bruit(.7)); C *= (1 + fi * .012)[..., None]
        for a in s.encres:
            m = np.asarray(a.im.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255
            if any(a.dec):
                m = ndi.shift(m, (a.dec[1], a.dec[0]), order=1, mode="nearest")
            g, fin = norme(bruit(26)), norme(bruit(1.1)); bord = np.clip(m - ndi.gaussian_filter(m, 1.6), 0, 1); d = a.op * (1 - .10 * usure * np.clip(g, 0, 3)) * (1 - .30 * usure * np.clip(fin - 1.5, 0, 1)); m = np.clip(m * d + bord * .10 * m, 0, 1)
            C = C * (1 - m[..., None]) + a.col * (.93 + .07 * C) * m[..., None]
        return np.clip(C, 0, 1)


# ------------------------------------------------------------------ ornaments, all in label pixels
def cercle(x, y, r, n=48, a0=0, a1=2 * PI, ry=None):
    return [(x + r * math.cos(a0 + (a1 - a0) * i / n), y + (ry or r) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def etoile(x, y, r, n=8, creux=.55, a=0):
    return [(x + (r if i % 2 == 0 else r * creux) * math.sin(a + i * PI / n), y - (r if i % 2 == 0 else r * creux) * math.cos(a + i * PI / n)) for i in range(2 * n)]


def soleil(e, x, y, r0, r1, n=24, w=.5):
    for i in range(n):
        a = i * 2 * PI / n; e.poly([(x + r0 * math.cos(a - w * PI / n), y + r0 * math.sin(a - w * PI / n)), (x + r1 * math.cos(a - w * PI / n), y + r1 * math.sin(a - w * PI / n)), (x + r1 * math.cos(a + w * PI / n), y + r1 * math.sin(a + w * PI / n)), (x + r0 * math.cos(a + w * PI / n), y + r0 * math.sin(a + w * PI / n))])


def frise(e, x0, x1, y, h, motif="dents", pas=None):
    """Band of Kabyle pottery: dents, losanges, chevrons, damier."""
    n = max(1, round((x1 - x0) / (pas or h))); p = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * p
        if motif == "dents":
            e.poly([(a, y + h), (a + p / 2, y), (a + p, y + h)])
        elif motif == "losanges":
            e.poly([(a, y + h / 2), (a + p / 2, y), (a + p, y + h / 2), (a + p / 2, y + h)]); f = e.f; e.f = 255 - f; e.poly([(a + p * .28, y + h / 2), (a + p / 2, y + h * .28), (a + p * .72, y + h / 2), (a + p / 2, y + h * .72)]); e.f = f; e.rond(a + p / 2, y + h / 2, h * .07)
        elif motif == "chevrons":
            e.ligne([(a, y + h), (a + p / 2, y), (a + p, y + h)], h * .22)
        else:
            q = h / 3; [e.rect(a + ((j % 2) * p / 2), y + j * q, a + ((j % 2) + 1) * p / 2, y + (j + 1) * q) for j in range(3)]


def feuille(x, y, l, a, w=.13):
    c, s = math.cos(a), math.sin(a); return [(x + c * l * q - s * l * z, y + s * l * q + c * l * z) for q, z in ((0, 0), (.25, w * .8), (.55, w), (.82, w * .55), (1, 0), (.82, -w * .55), (.55, -w), (.25, -w * .8))]


def rameau(e, fr_, x, y, l, a, n=8, courbe=.35, f=.24, e_=3, fruits=True, graine=1):
    """Olive sprig: leaves in the ink e, olives in fr_."""
    r = random.Random(graine); P = []; q = a
    for i in range(n * 2 + 1):
        P.append((x, y, q)); x += math.cos(q) * l / (n * 2); y += math.sin(q) * l / (n * 2); q += courbe / (n * 2) * 2
    e.ligne([p[:2] for p in P], e_, True)
    for i in range(1, n * 2 + 1):
        px, py, q = P[i]; s = 1 if i % 2 else -1; L = l * f * (1 - .45 * i / (n * 2)) * r.uniform(.85, 1.15); e.poly(feuille(px, py, L, q + s * r.uniform(.55, .85)))
        if fruits and i % 3 == 0:
            ox, oy = px + math.cos(q + s * 1.9) * L * .38, py + math.sin(q + s * 1.9) * L * .38; e.ligne([(px, py), (ox, oy)], e_ * .5); fr_.poly([(ox + L * .15 * math.cos(t) * .8, oy + L * .20 * math.sin(t)) for t in np.linspace(0, 6.28, 20)])
    e.poly(feuille(P[-1][0], P[-1][1], l * f * .7, P[-1][2]))


def epi(e, x, y, l, a, n=9, w=.10):
    """Ear of wheat with its beards."""
    c, s = math.cos(a), math.sin(a); e.ligne([(x - c * l * .9, y - s * l * .9), (x + c * l, y + s * l)], l * .022)
    for i in range(n):
        q = i / n
        for k in (-1, 1):
            px, py = x + c * l * q * .9, y + s * l * q * .9; e.poly(feuille(px, py, l * .24, a + k * .42, .20)); e.ligne([(px + math.cos(a + k * .3) * l * .2, py + math.sin(a + k * .3) * l * .2), (px + math.cos(a + k * .22) * l * .52, py + math.sin(a + k * .22) * l * .52)], l * .008)
    e.poly(feuille(x + c * l * .85, y + s * l * .85, l * .26, a, .18))


def montagnes(w, h, graine, n=4, bas=.95, haut=.35, dur=1.7):
    """Heights (in fractions of h, from the top) of n ridges, the first one farthest: jagged like the Djurdjura, rounder nearer."""
    r = np.random.default_rng(graine); x = np.arange(w); out = []
    for k in range(n):
        q = np.zeros(w); a = 1.0; f = 1.6 + k * .4
        for o in range(7):
            p = r.random(int(f) + 3); t = x / w * f; i = t.astype(int); u = t - i; q += a * (p[i] * (1 - u) + p[i + 1] * u); a /= dur + k * .35; f *= 2.1
        q = (q - q.min()) / (np.ptp(q) + 1e-9); m = haut + (bas - haut) * k / max(1, n - 1) * .8; out.append(m + (1 - q) * .22 * (1 - .45 * k / n))
    return out


def crete(e, q, x, y, w, h):
    e.poly([(x, y + h)] + [(x + i, y + min(1, a) * h) for i, a in enumerate(q[:int(w) + 1])] + [(x + w, y + h)])


def griffonne(e, texte, x, y, taille, larg, w=.12, inter=2.6, graine=1, pente=.22):
    """A line of real handwriting (ecriture.py), for addresses: taille = height of a small letter."""
    import ecriture
    for c in texte:                                                            # capitals and figures the letter never needed: the printed skeleton, joined to nothing
        if c in "0123456789/:" or c.isupper() and c not in ecriture.CAP and c in lettres.LETTRES:
            z, q = lettres.LETTRES[c]; q = [[(u * 2.0, v * 2.15) for u, v in p] for p in q]; ecriture.CAP[c] = (q[0], z * 2.0 + .35, q[1:])
    ecriture.L.setdefault("k", ([(0, .05), (.42, 1.15), (.60, 2.25), (.44, 2.60), (.28, 2.10), (.24, .02), (.32, .55), (.66, .98), (.74, .72), (.34, .50), (.62, .22), (.86, 0), (1.18, .32)], 1.16, 0, []))
    ecriture.L.setdefault("w", ([(0, .05), (.22, .92), (.30, .18), (.52, .02), (.70, .85), (.78, .16), (1.0, .02), (1.20, .90), (1.45, .92)], 1.42, 1, []))
    k = taille / 2.0; S, _, n = ecriture.ecrire(texte, larg / k, interligne=inter * 2, h=2.0, pente=pente, graine=graine)
    for s in S:
        e.ligne([(x + a * k, y - b * k) for a, b, _ in s], taille * w, True)
    return n


def menu(e, x0, x1, y0, y1, h, graine=1, mots=None, cote="droite", gras=.62, inter=1.75):
    """Small print in Arabic, justified, from everyday words when none are given."""
    r = random.Random(graine); L = mots.split() if mots else None; i = 0; y = y0 + h
    while y < y1:
        l, m = 0, []
        while True:
            if L is not None and i >= len(L):
                break
            q = L[i] if L is not None else r.choice(MOTS); lq = arabe.largeur(q, h) ; esp = h * .42
            if m and l + lq + esp * len(m) > x1 - x0:
                break
            m.append((q, lq)); l += lq; i += 1
        if not m:
            break
        fin = L is not None and i >= len(L) or L is None and r.random() < .10; e_ = h * .5 if fin or len(m) < 2 else (x1 - x0 - l) / (len(m) - 1); x = x1
        for q, lq in m[:max(2, int(len(m) * r.random())) if fin and L is None else None]:
            e.ar(q, x, y, h, gras, cote="droite"); x -= lq + e_
        y += h * inter
    return y


MOTS = "في من على إلى عن مع بعد قبل كل هذا هذه التي الذي أن ما لا قد كما حيث بين أمام القرية الجبل الطريق البلدية الماء المدرسة الشتاء السكان الأشغال المصالح الأسبوع الماضي صباح أمس اليوم المنطقة الولاية الفلاحين الزيتون الزيت السوق الأسعار الموسم الجني الثلوج الأمطار الكهرباء الحافلة الخط الموظفين القراء الرسالة الجواب انتظار منذ عدة أسابيع أشهر سنوات وقد كان يجري تم تمت سوف يتم المقبل القادم الجديد القديم الكبير الصغير اللجنة الرئيس المدير الشباب المباراة الفريق النتيجة الملعب المستوصف الطبيب الدواء العائلة الأطفال التلاميذ المعلمين الكتب".split()
