"""Materials of the review: wool and silk of the burnous, fleece, crust of the bread.

usage: textures_tissus.py [names]    writes game/assets/textures/<name>_{albedo,normal,orm}.webp
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures_maison import *
from textures_cuisine import champ


def armure(n, seed, gx, gy, irr=.35, torsion=5):
    """Plain weave, thread by thread: height 0..1, tone of each thread, twist. gx, gy: threads across the tile."""
    r = np.random.default_rng(seed); u, v = grid(n); w1, w2 = spectral(n, seed + 1, 2.0, 2, 24, (1, .25)) * irr * .5, spectral(n, seed + 2, 2.0, 2, 24, (.25, 1)) * irr * .5; X, Y = (u * gx + w1) % gx, (v * gy + w2) % gy; i, j = X.astype(int) % gx, Y.astype(int) % gy; fx, fy = X % 1 - .5, Y % 1 - .5
    ex, ey = r.normal(0, 1, gx).astype(np.float32), r.normal(0, 1, gy).astype(np.float32); grosx = 1 + .16 * ex[i] + .22 * spectral(n, seed + 3, 1.4, 6, 90, (.05, 1)); grosy = 1 + .16 * ey[j] + .22 * spectral(n, seed + 4, 1.4, 6, 90, (1, .05)); q = ((i + j) % 2 == 0)
    c = lambda f, g: np.sqrt(np.clip(1 - (f / (.52 * np.clip(g, .6, 1.5))) ** 2, 0, 1)); on = np.cos(np.pi * fy), np.cos(np.pi * fx); hx = c(fx, grosx) * (.55 + .45 * np.where(q, on[0], -.35 * on[0])); hy = c(fy, grosy) * (.55 + .45 * np.where(q, -.35 * on[1], on[1])); des = hx > hy
    h = np.maximum(hx, hy); ton = np.where(des, ex[i], ey[j]); tw = np.where(des, np.sin((fx + fy * 1.0) * np.pi * torsion), np.sin((fy - fx * 1.0) * np.pi * torsion)); return h, ton, tw


@mat(.80, "nouvelle matière : laine blanche foulée des burnous", 2048)
def laine_burnous():
    """Undyed wool woven at home and trodden in soapy water: threads half felted together, fluff, faint silk stripes, yellowed, a little dirt, moth nibbles."""
    n = 2048; u, v = grid(n); h, ton, tw = armure(n, 13901, 380, 380); a, b, c = champ(n, 13902, 2.3, 1), champ(n, 13903, 2.0, 3), champ(n, 13904, 1.3, 40); f1, f2 = spectral(n, 13905, .55, 120, None, (1, .35)), spectral(n, 13906, .55, 120, None, (.35, 1)); fe = smooth(b * .6 + c * .4, .34, .72)
    ray = sum(np.exp(-(((v - y) % 1 + .5) % 1 - .5) ** 2 / (2 * s * s)) for y, s in ((.12, .0022), (.128, .0010), (.62, .0022), (.628, .0010))); C = mix(rgb(198, 184, 154), rgb(176, 156, 118), smooth(a, .3, .85)); C = C * (1 + ton * .035 * (1 - .5 * fe) + tw * .035 * (1 - fe) + (f1 + f2) * .020 + (h - .6) * .22 * (1 - .55 * fe))[..., None]; C = mix(C, rgb(216, 206, 180), np.clip(ray, 0, 1) * .35)
    sale = smooth(champ(n, 13907, 1.9, 2), .58, .90); C = mix(C, rgb(120, 98, 68), sale * .26); t = blur(b, 2); C = mix(C, rgb(140, 112, 72), np.exp(-((t - .63) / .007) ** 2) * .22); d, i = voronoi(n, 420, 13908, 1, wobble=.004); r = np.random.default_rng(13909).random((420, 2)).astype(np.float32)[i]; mi = (r[..., 0] > .90) * (1 - smooth(d[..., 0], .0012, .0045)); C = mix(C, rgb(70, 56, 40), mi * .75)
    H = h * .00042 * (1 - .60 * fe) + (f1 + f2) * .00007 + tw * .00003 * (1 - fe) - mi * .0008 + blur(c, 1.5) * .00018; save("laine_burnous", C, H, np.clip(.93 + .04 * fe - .10 * np.clip(ray, 0, 1), 0, 1), size=.80, ao_k=.6)


@mat(.10, "nouvelle matière : soie tressée (ganses, glands et brandebourgs des burnous)", 512)
def soie_burnous():
    """Floss silk, ivory gone yellow: fine strands, dirt between them."""
    n = 512; u, v = grid(n); p = np.sin((u * 26 + v * 9) * 2 * np.pi); f = spectral(n, 13921, .9, 10, None, (1, .12)); a = champ(n, 13922, 2.0, 2); C = mix(rgb(206, 190, 150), rgb(170, 146, 98), a) * (1 + p * .10 + f * .05)[..., None]; C = mix(C, rgb(92, 72, 46), smooth(-p, .55, 1) * .35); save("soie_burnous", C, p * .00010 + f * .00004, .52 + .12 * a, size=.10, ao_k=.6)


PORTRAITS = ["portrait_femme", "portrait_femme_salon", "portrait_soeurs", "portrait_soeurs_salon", "portrait_famille", "portrait_famille_salon"]
MECHES = 4                                                     # tufts side by side on the sheet


@mat(.05, "nouvelle matière : mèches de la toison (découpées par l'alpha, deux faces ; quatre touffes côte à côte, racine en bas)", 1024, True)
def toison_meche():
    """Four tufts of wool, fibre by fibre: crimped strands that share their wave, close into points, cream at the root, grey and dirty at the tip."""
    mx = lambda a, b, k: np.asarray(a, np.float32) * (1 - np.asarray(k)[:, None]) + np.asarray(b, np.float32) * np.asarray(k)[:, None]
    n = 1024; S_ = 2; N = n * S_; A_ = np.zeros((N, N), np.float32); C = np.zeros((N, N, 3), np.float32); C[:] = rgb(150, 132, 100); H = np.zeros((N, N), np.float32); g = np.random.default_rng(13931); t = (np.arange(N) + .5) / N; y = np.arange(N)
    for col in range(MECHES):
        cx, W = (col + .5) / MECHES * N, N / MECHES
        brins_ = [(q, z) for z, q in enumerate(g.permutation(11))]
        for q, z in brins_:                                                    # strands, back to front
            x0 = (q - 5) / 11 * .74 + g.normal(0, .02); x1 = x0 * g.uniform(.75, 1.15) + g.normal(0, .06); fin = g.uniform(.72, 1.0) * (1 - .35 * abs(x0)); fr, ph, am = g.uniform(5.5, 8.5), g.uniform(0, 6.28), g.uniform(.022, .038); f2, p2 = g.uniform(1, 2), g.uniform(0, 6.28); la = g.uniform(.075, .11); ton = g.uniform(.84, 1.10)
            axe = x0 + (x1 - x0) * t + am * np.sin(t * fr * 6.28 + ph) * np.clip(t * 4, .2, 1) + .03 * np.sin(t * f2 * 6.28 + p2)
            for k in range(46):
                e = g.normal(0, .5); en = np.clip(1 - (t / fin) ** 2.6, 0, 1) * .85 + .10; x = cx + (axe + e * la * en + .006 * np.sin(t * g.uniform(12, 22) * 6.28 + g.uniform(0, 6.28)) + (.05 * g.normal() * np.clip(t - .5, 0, 1) if g.random() < .18 else 0)) * W * .93; bout = fin * g.uniform(.82, 1.06); ok = t < bout; w = g.uniform(1.3, 2.6); zf = z / 11 + .10 * (1 - min(1, abs(e))) + .05 * g.random(); base = mx(rgb(186, 166, 124), rgb(212, 199, 168), smooth(t, .02, .45)); base = mx(base, rgb(150, 132, 104), smooth(t / fin, .72, 1.05) * .75) * (ton * g.uniform(.80, 1.12) * (1 + .10 * np.sin(t * fr * 6.28 + ph + 1.2)) * (.62 + .38 * smooth(t, 0, .28)))[:, None]
                for d in range(-3, 4):
                    xi = np.floor(x).astype(int) + d; c = np.clip(w - np.abs(xi + .5 - x), 0, 1) * ok * np.clip((bout - t) * 40, 0, 1); m = (xi >= int(cx - W / 2) + 2) & (xi < int(cx + W / 2) - 2); yy, xx, c = y[m], xi[m], c[m]; p = (c > .30) & (zf >= H[yy, xx] - .16); A_[yy, xx] = np.maximum(A_[yy, xx], c); C[yy[p], xx[p]] = base[yy[p]] * (.60 + .40 * c[p])[:, None]; H[yy[p], xx[p]] = zf
    red = lambda q: q.reshape(n, S_, n, S_, *q.shape[2:]).mean((1, 3)); A_, C, H = red(A_)[::-1], red(C)[::-1], red(H)[::-1]; save("toison_meche", C, H * .0016, np.full((n, n), .88, np.float32), size=.05, ao_k=.6, alpha=np.clip(A_ * 1.35, 0, 1))


@mat(.27, "nouvelle matière : croûte de la galette de semoule (posée, vue d'en haut)", 1024, True)
def galette():
    """Aghroum: semolina dough cooked on a ridged clay plate: rows of scorched dots, pale rim, grains, fine cracks, dust of three days."""
    n = 1024; u, v = grid(n); x, y = (u - .5) * .27, (v - .5) * .27; r_ = np.hypot(x, y) / .122; a, b, c_ = champ(n, 13951, 1.9, 3), champ(n, 13952, 1.4, 14), champ(n, 13953, .8, 70); C = mix(rgb(196, 154, 92), rgb(170, 118, 60), smooth(a * .7 + b * .3, .3, .8)); C = mix(C, rgb(214, 186, 134), smooth(r_, .86, .99) * .75)
    p = .0125; j = np.round(y / p); xi = x + (j % 2) * p / 2 + .0012 * (a - .5); d = np.hypot(((xi / p + .5) % 1 - .5) * p, (y - j * p)); bru = (1 - smooth(d, .0016, .0048)) * smooth(b * .55 + a * .60, .40, .72) * (1 - smooth(r_, .82, .95)); C = mix(C, rgb(84, 48, 24), bru * .80); C = mix(C, rgb(38, 24, 15), smooth(bru * (b + .3), .62, .95) * .75); pl = smooth(champ(n, 13954, 2.0, 4), .66, .86) * (1 - smooth(r_, .80, .97)); C = mix(C, rgb(112, 66, 32), pl * .55)
    dv, iv = voronoi(n, 26000, 13955, 1); g = np.random.default_rng(13956).random(26000).astype(np.float32)[iv]; C = C * (.90 + .20 * g)[..., None]; C = mix(C, rgb(226, 206, 160), (g > .93) * .5); f = cracks(n, 16, 13957, .00045, .03, .45); C = mix(C, rgb(96, 62, 34), f * .7); C = mix(C, rgb(168, 156, 132), smooth(c_ * .4 + a * .6, .55, .9) * .22)
    save("galette", C, (g - .5) * .00016 + b * .0009 + c_ * .0003 - bru * .0004 - f * .0009, .80 + .08 * c_, size=.27, ao_k=.9)


# ---------------------------------------------------------------- family pictures: taken by portraits.py, printed here
@mat(.40, "nouvelle matière, remplace photo1 : la femme seule, visage gratté (cadre_1)", 1024, True)
def portrait_femme():
    import portraits as p
    p.ecrire("portrait_femme", .40, "femme", .30, .40, 71, gratte=[p.VISAGES["femme"][0]], marge=.012)


@mat(.40, "nouvelle matière : la même photo, intacte (buffet du salon)", 1024, True)
def portrait_femme_salon():
    import portraits as p
    p.ecrire("portrait_femme_salon", .40, "femme", .26, .34, 72, marge=.010)


@mat(.30, "nouvelle matière, remplace photo2 : les deux sœurs (cadre_2)", 1024, True)
def portrait_soeurs():
    import portraits as p
    p.ecrire("portrait_soeurs", .30, "soeurs", .24, .30, 73, marge=.010, pli=(.70, .06))


@mat(.27, "nouvelle matière : les deux sœurs, une autre pose (buffet du salon)", 1024, True)
def portrait_soeurs_salon():
    import portraits as p
    p.ecrire("portrait_soeurs_salon", .27, "soeurs_b", .20, .27, 74, marge=.009)


@mat(.44, "nouvelle matière, remplace photo3 : la famille, un visage gratté, deux pieds nus sous la toile (cadre_3)", 1024, True)
def portrait_famille():
    import portraits as p
    p.ecrire("portrait_famille", .44, "famille", .34, .44, 75, gratte=[p.VISAGES["famille"][0]], marge=.013, eclaircir=[(.846, .762, .042, 2.4), (.932, .764, .044, 3.6)])


@mat(.72, "nouvelle matière : la famille ; la femme grattée n'y est plus (grand cadre du salon)", 1024, True)
def portrait_famille_salon():
    import portraits as p
    p.ecrire("portrait_famille_salon", .72, "famille_b", .55, .72, 76, marge=.020)


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if not a.startswith("-")] or ["laine_burnous", "soie_burnous", "toison_meche", "galette"] + PORTRAITS
    for k in noms:
        globals()[k](); print(k, flush=True)
