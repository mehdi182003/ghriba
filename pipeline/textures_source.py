"""Materials of the spring (tala): damp limewash, vault with its drips, wet dressed stone, paving, mossy rock, water plants, veil of the bride. Same conventions as textures_maison.py.

`python pipeline/textures_source.py [name ...]`
"""
from textures_moulin import *
from textures_vegetal import planche, _teinte
from textures_mare import pied
import textures_sous_sol as tss

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


VERT, OLIVE, NOIRV = rgb(74, 88, 42), rgb(96, 98, 52), rgb(30, 34, 24)


def capture(f, module):
    """Runs a material of another file and keeps its maps instead of writing them: albedo, relief, roughness."""
    G, s, r = {}, module.save, getattr(module, "releve", None); module.save = lambda nom, c, h, ro, **k: G.update(c=np.asarray(c, np.float32), h=np.asarray(h, np.float32), r=np.broadcast_to(np.asarray(ro, np.float32), h.shape).copy()); module.releve = lambda *a: None
    try:
        f()
    finally:
        module.save, module.releve = s, r
    return G["c"], G["h"], G["r"]


def vert(n, s, part, fin=70):
    """Green film of a wall that never dries: 0 to 1, more where part is high; ragged at every size."""
    q = champ(n, s, 2.0, 2) * .45 + champ(n, s + 1, 1.5, 12) * .35 + champ(n, s + 2, 1.0, fin) * .20; return smooth(q, 1.02 - part, 1.30 - part)


# ------------------------------------------------------------------ walls, vault, floor, rock
def chaux_humide(s, n=2048):
    """Two metres by two of limewashed rubble, V is the height: bloom and flakes high up, black drips, then green, then slime at the foot."""
    u, v = grid(n); z = (1 - v) * 2.0; a, b, f = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), champ(n, s + 2, 1.2, 40); g_ = spectral(n, s + 3, .9, 90); mo, d, pid, r = pierres(n, 150, s + 4, .010, (1, 1), .010, 2.0, .012); bosse = blur(np.clip(d / .030, 0, 1) ** .6 * mo, 9)
    couches = blur(champ(n, s + 5, 2.2, 3, 40), 2); brosse = spectral(n, s + 6, 1.8, 12, 120, (.35, 1)); nu, rim = ecailles(n, s + 7, np.clip(.20 + .26 * a + .30 * smooth(.95 - z, 0, .8), 0, .62)); nu, rim = blur(nu, .9), blur(rim, .7)
    c = mix(rgb(206, 200, 184), rgb(176, 166, 144), a * .55 + b * .35) * (.94 + .05 * brosse + g_ * .025)[..., None]; c = mix(c, rgb(134, 164, 172), smooth(champ(n, s + 8, 2.4, 1), .56, .80) * .30 * (1 - nu)); des = mix(rgb(150, 128, 96), rgb(112, 98, 78), b) * (1 + g_ * .06)[..., None]; pi_ = mix(rgb(132, 126, 112), rgb(98, 96, 90), r[pid][..., 0]) * (.90 + .2 * f)[..., None]; des = mix(des, pi_, mo * smooth(bosse, .45, .75) * .8); c = mix(c, des, nu)
    h = bosse * .0085 + couches * .0016 + b * .0012 + brosse * .00022 - nu * .0014 + rim * .0008 + g_ * .00006; ro = .90 - .03 * a + nu * .03
    cou = coulures(n, s + 9, 95, 2.4, .34, .42); noir = np.clip(cou * .85 + smooth(champ(n, s + 10, 1.8, 3, None, (1, .28)), .62, .86) * .55, 0, 1); c = mix(c, rgb(64, 62, 52), noir * .62); c = mix(c, rgb(214, 208, 192), smooth(champ(n, s + 11, 1.6, 9), .70, .84) * smooth(z, .7, 1.2) * .40)      # black drips, white salts
    lim = .92 + (champ(n, s + 12, 2.1, 1) - .5) * .85 + (champ(n, s + 13, 1.5, 9) - .5) * .30; k = vert(n, s + 14, smooth(lim - z, -.20, .75) * .95 + cou * .22); c = mix(c, mix(VERT, OLIVE, f) * (.70 + .5 * b)[..., None], k * .80); gr_ = champ(n, s + 18, 1.5, 7); limon = smooth(lim * .26 + (gr_ - .5) * .34 - z + (f - .5) * .16, -.10, .22) * (.55 + .45 * smooth(champ(n, s + 19, 1.7, 5, 90), .30, .60)); lm = mix(mix(rgb(56, 62, 34), rgb(38, 38, 27), f), rgb(84, 86, 44), smooth(champ(n, s + 20, 1.4, 14), .56, .80) * .8); c = mix(c, lm * (.72 + .5 * blur(bosse, 2))[..., None], limon * .86); st = coulures(n, s + 21, 60, 2.6, .20, .15) * smooth(.9 - z, 0, .4); c = mix(c, rgb(120, 122, 82), st * .30)
    p, i = voronoi(n, 9000, s + 15, 1, wobble=.001); q = alea(9000, 3, s + 16, i); pic = (q[..., 0] < .24 * smooth(champ(n, s + 17, 2.0, 5), .45, .75) * smooth(z, .3, .9)) * (1 - smooth(p[..., 0] * 2, .0014 + .0030 * q[..., 1], .0026 + .0040 * q[..., 1])); c = mix(c, rgb(44, 44, 38), pic * .80)      # mould in dots
    eau = np.clip(np.maximum(limon, k * .55) + cou * .35 * smooth(1.5 - z, 0, .6), 0, 1); return c * (1 - .20 * eau)[..., None], h + k * f * .0011 + limon * f * .0012, np.clip(ro - eau * .58 + pic * .02, .16, .96)


@mat(2.0, "nouvelle matière : murs de la source, de 0 à 2 m (V = hauteur), chaux humide verdie au pied ; image deux fois plus large que haute : 4 m sur 2 m", 2048)
def chaux_source():
    n = 2048; A, B = chaux_humide(17000), chaux_humide(17100); u, v = grid(n); w = (champ(n, 17190, 2.0, 5) - .5) * .5; k = smooth(np.minimum(u, 1 - u) + w * .06, .015, .060); f = lambda a, b: k[..., None] * b + (1 - k[..., None]) * a if a.ndim == 3 else k * b + (1 - k) * a; F_ = [np.concatenate([a, f(a, b)], 1) for a, b in zip(A, B)]; save("chaux_source", F_[0], assagir(F_[1].astype(np.float32), 2.0), F_[2], size=4.0, ao_k=.9)


@mat(2.0, "nouvelle matière : enduit de la voûte, gouttes, dépôts de calcaire, suie des lampes", 2048)
def voute_source():
    """Lime plaster over the stones of the vault: every drop leaves a ring, then a small straw of calcite; mould between, smoke of sixty years of lamps."""
    n = 2048; s = 17200; a, b, f, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), champ(n, s + 2, 1.2, 40), spectral(n, s + 3, .9, 90); u, v = grid(n); w = spectral(n, s + 4, 3.0, 3, 20) * .008; lit = np.abs(((v + w) * 9) % 1 - .5) * 2; lits = blur(smooth(lit, .0, .16), 5)
    nu, rim = ecailles(n, s + 5, .16 + .22 * a); nu, rim = blur(nu, .9), blur(rim, .7); c = mix(rgb(182, 174, 152), rgb(142, 132, 110), a * .55 + b * .4) * (.93 + .08 * f + g_ * .03)[..., None]; c = mix(c, mix(rgb(128, 108, 80), rgb(100, 90, 74), b) * (1 + g_ * .05)[..., None], nu); h = lits * .0035 + b * .0036 + blur(f, 1.5) * .0008 - nu * .0015 + rim * .0008 + g_ * .00006
    c = mix(c, rgb(58, 52, 44), smooth(champ(n, s + 6, 2.2, 2) * .7 + b * .3, .56, .84) * .60); p, i = voronoi(n, 150, s + 7, 1, wobble=.004); r = alea(150, 4, s + 8, i); R_ = .018 + .055 * r[..., 1] ** 2; q = p[..., 0] * 2.0 / R_ * (1 + .35 * (b - .5)); on = r[..., 0] < .80      # drops
    bouton = on * np.exp(-(q / .30) ** 2); an = on * sum(np.exp(-((q - t) / .06) ** 2) * k for t, k in ((1.0, .9), (.74, .5), (1.28, .35))); c = mix(c, rgb(206, 198, 176), np.clip(bouton * 1.2 + an * .45, 0, 1) * .85); c = mix(c, rgb(122, 92, 56), on * smooth(1.35 - q, 0, .5) * (1 - bouton) * (.10 + .30 * r[..., 2])); h = h + bouton * .0052 + an * .0007
    p, i = voronoi(n, 12000, s + 9, 1, wobble=.001); r = alea(12000, 3, s + 10, i); pic = (r[..., 0] < .42 * smooth(champ(n, s + 11, 2.0, 4), .42, .72)) * (1 - smooth(p[..., 0] * 2, .0014 + .0040 * r[..., 1] ** 2, .0028 + .0052 * r[..., 1] ** 2)); c = mix(c, rgb(40, 40, 34), pic * .78); ve = vert(n, s + 12, .30 + .18 * a); c = mix(c, mix(VERT, NOIRV, f), ve * .55); crq = cracks(n, 22, s + 13, .0010, .02, .55); c = mix(c, rgb(36, 32, 26), crq * .85); c = mix(c, rgb(198, 190, 168), blur(crq, 4) * .5 * (1 - crq))
    eau = np.clip(on * smooth(1.2 - q, 0, .6) + ve * .5, 0, 1); save("voute_source", c * (1 - .12 * eau)[..., None], assagir((h - crq * .0025).astype(np.float32), 2.0), np.clip(.90 - eau * .52, .2, .95), size=2.0, ao_k=.8)


@mat(1.0, "nouvelle matière : pierre taillée des bassins, des arcs et du pilier, mouillée, verdie dans les creux", 2048)
def pierre_source():
    """Pale limestone dressed with a point, worn by water, hands and hems: green in every hollow, runs of lime, polished on the edges."""
    n = 2048; s = 17300; a, b, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), spectral(n, s + 2, .9, 100); d, i = voronoi(n, 2200, s + 3, 2, wobble=.006); r = alea(2200, 4, s + 4, i); u, v = grid(n); an = .5 + (r[..., 0] - .5) * .9; t = np.sin((u * np.cos(an) + v * np.sin(an)) * 2 * np.pi * 90 + r[..., 1] * 6.28 + spectral(n, s + 5, 2, 6, 60) * .22); us = smooth(champ(n, s + 6, 2.2, 2), .34, .66); trait = blur(np.clip(t, 0, 1) ** 1.5 * (r[..., 2] > .42) * (.35 + .65 * r[..., 3]), 1.1) * (1 - us)
    dp, ip = voronoi(n, 9000, s + 7, 1, wobble=.0012); rp = alea(9000, 2, s + 8, ip); tr = blur((rp[..., 0] > .55) * (1 - smooth(dp[..., 0] * (1 + .5 * (b - .5)), .0002 + .0022 * rp[..., 1] ** 5, .0012 + .0044 * rp[..., 1] ** 5)), .7) * smooth(champ(n, s + 16, 1.9, 3), .34, .72); ecl = smooth(champ(n, s + 9, 2.1, 7, 90), .72, .78) * (1 - us * .5)
    h = b * .0032 + champ(n, s + 10, 1.8, 20, 200) * .0012 - trait * .0015 - tr * .0024 - ecl * .0022 + g_ * .00007; creux = np.clip((blur(h, 14) - h) * 700, 0, 1); c = mix(rgb(158, 150, 130), rgb(116, 110, 96), a * .55 + b * .45) * (1 + g_ * .045)[..., None]; c = mix(c, rgb(140, 118, 84), smooth(champ(n, s + 11, 2.2, 2), .60, .86) * .34)
    ve = np.clip(vert(n, s + 12, .44 + .30 * a) * .9 + creux * .60, 0, 1); c = mix(c, mix(rgb(82, 90, 46), rgb(44, 48, 32), champ(n, s + 13, 1.5, 12)), ve * .66); c = mix(c, NOIRV, np.clip(tr * .70 + trait * .18 + creux * .25, 0, 1)); cal = coulures(n, s + 14, 34, 5.0, .30, .25); c = mix(c, rgb(192, 184, 162), cal * .50); h = h + blur(cal, 2) * .0010; lig = cracks(n, 9, s + 15, .0009, .03, .6); c = mix(c, NOIRV, lig * .8); c = mix(c, rgb(170, 160, 138), us * smooth(h, .0020, .0042) * .28)
    h = h - lig * .002; releve("pierre_source", h); save("pierre_source", c, h, np.clip(.66 - ve * .20 - us * .26 + creux * .10 - cal * .06, .16, .9), size=1.0, ao_k=.8)


@mat(2.6, "nouvelle matière : dalles du parvis et du sol de la voûte, usées, mousse dans les joints, flaques", 2048)
def dalle_source():
    """Irregular slabs laid by the village: hollowed by feet, moss and mud in the joints, thin sheets of water that never dry."""
    n = 2048; s = 17400; T = 2.6; a, b, f, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), champ(n, s + 2, 1.2, 40), spectral(n, s + 3, .9, 90); mo, d, pid, r = pierres(n, 34, s + 4, .011, (1, 1), .012, T, .020); r1 = np.random.default_rng(s + 5).random((40, 5)).astype(np.float32)[np.asarray(pid).astype(int) % 40]
    u, v = grid(n); bord = np.clip(d / .045, 0, 1); inc = (r1[..., 0] - .5) * .0055 + blur((r1[..., 1] - .5), 1) * 0; dalle = blur(mo, 2.5) * (.0125 + inc) + np.sqrt(bord) * .0034 * mo + b * .0026 * mo + champ(n, s + 6, 1.6, 16, 160) * .0010; us = smooth(champ(n, s + 7, 2.2, 2), .30, .68) * smooth(d, .02, .10); dalle = dalle - us * .0034
    dp, ip = voronoi(n, 15000, s + 8, 1, wobble=.0007); rp = alea(15000, 2, s + 9, ip); tr = blur((rp[..., 0] > .62) * (1 - smooth(dp[..., 0] * T, .0010 + .0050 * rp[..., 1] ** 3, .0030 + .0070 * rp[..., 1] ** 3)), .7) * mo * (1 - us); lig = cracks(n, 16, s + 10, .0011, .03, .5) * mo; lam = smooth(champ(n, s + 17, 2.0, 5, 80), .66, .70) * mo      # flaked away in sheets
    c = mix(mix(rgb(146, 138, 120), rgb(108, 106, 98), r1[..., 1]), rgb(134, 116, 88), smooth(r1[..., 2], .62, .95) * .55) * (.82 + .30 * b + g_ * .05)[..., None]; c = mix(c, rgb(166, 158, 138), us * .30); c = mix(c, NOIRV, np.clip(tr * .6 + lig * .8, 0, 1)); jo = 1 - mo; mou = np.clip(jo * smooth(champ(n, s + 11, 1.9, 3), .20, .50) + vert(n, s + 12, .22 + .25 * a) * smooth(.05 - d, -.02, .05) * .9, 0, 1); terre = mix(rgb(70, 60, 42), rgb(44, 38, 28), f); c = mix(c, terre, blur(jo, 1.2) * .95); mm = mix(rgb(88, 94, 46), rgb(52, 58, 32), champ(n, s + 13, 1.0, 90)) * (.7 + .5 * f)[..., None]; c = mix(c, mm, mou * .90)
    h = dalle - tr * .0022 - lig * .0026 - lam * .0020 + jo * (f * .0030 + b * .0020) + mou * (.0040 + .0036 * champ(n, s + 14, 1.0, 90)) + g_ * .00007; q = blur(h, 26); fl = smooth(champ(n, s + 15, 2.5, 1) * .75 + (1 - norm01(q)) * .45, .74, .86); niveau = float(np.percentile(h[mo > .5], 34)); fl = fl * smooth(niveau + .0008 - h, -.0010, .0008); h2 = h * (1 - fl) + niveau * fl; hum = np.clip(smooth(champ(n, s + 16, 2.3, 1) + (b - .5) * .3, .34, .66) + blur(fl, 14) * 1.5, 0, 1); c = c * (1 - .34 * hum * (1 - mou * .5))[..., None]
    releve("dalle_source", h2); save("dalle_source", c, assagir(h2.astype(np.float32), T), np.clip((.80 - us * .14 + mou * .10) * (1 - hum * .52) * (1 - fl) + .045 * fl, .04, .95), size=T, ao_k=.9)


@mat(2.5, "nouvelle matière : roche vive de la source, ruisselante, mousse sur les ressauts", 2048)
def roche_source():
    """The bedrock behind the vault: the same limestone as the cave below, in the open air: moss on every ledge, algae where it streams."""
    c, h, ro = capture(tss.roche_caverne, tss); c, h, ro = (q[:, ::-1].copy() for q in (c, h, ro)); n = 2048; s = 17500; a, b, f = champ(n, s, 2.3, 1), champ(n, s + 1, 1.7, 7), champ(n, s + 2, 1.0, 90); gris = (c @ np.array([.3, .59, .11], np.float32))[..., None]; c = gris * rgb(228, 226, 214)[None, None] * 1.12 * .75 + c * .30; hb = blur(h, 3); res = norm01(np.clip(np.roll(hb, -10, 0) - np.roll(hb, 10, 0), -.004, .004)); haut = norm01(hb - blur(h, 40))
    lic = smooth(champ(n, s + 3, 1.6, 10), .66, .76) * smooth(haut, .4, .7); c = mix(c, rgb(176, 176, 150), lic * .45); ve = vert(n, s + 4, .30 + .30 * a); c = mix(c, mix(VERT, NOIRV, b), ve * .55); gm = champ(n, s + 5, 2.4, 2, 40); m = smooth(res * .22 + gm * .62 + champ(n, s + 8, 1.6, 9) * .24 + (f - .5) * .16, .66, .80); mc = mix(mix(rgb(80, 86, 46), rgb(44, 50, 28), f), rgb(100, 90, 54), smooth(champ(n, s + 9, 1.8, 6), .58, .80) * .7) * (.55 + .65 * smooth(gm, .40, .85))[..., None]; c = mix(c, mc, m * .92); h = h + blur(m, 3) * (.010 + .0045 * champ(n, s + 6, 1.1, 60)); eau = smooth(champ(n, s + 7, 2.2, 1, None, (1, .35)) + (b - .5) * .25, .46, .74) * (1 - m * .8)
    releve("roche_source", h); save("roche_source", c * (1 - .28 * eau)[..., None], assagir(h.astype(np.float32), 2.5), np.clip(np.maximum(ro, .66) * (1 - eau * .58) + m * .12, .24, .96), size=2.5, ao_k=.9)


@mat(.40, "nouvelle matière : coussins de mousse", 1024)
def mousse_source():
    """Cushions of moss seen from close: tiny stars, last year's brown ones under them, a few capsules on their threads."""
    n = 1024; s = 17600; a, b = champ(n, s, 2.2, 2), champ(n, s + 1, 1.6, 9); d, i = voronoi(n, 5200, s + 2, 1, wobble=.002); r = alea(5200, 4, s + 3, i); u, v = grid(n); P = np.random.default_rng(s + 2).random((5200, 2)).astype(np.float32)[i]; dx, dy = (u - P[..., 0] + .5) % 1 - .5, (v - P[..., 1] + .5) % 1 - .5; R_ = .0085 + .0060 * r[..., 0]; q = np.hypot(dx, dy) / R_; et = .5 + .5 * np.cos(np.arctan2(dy, dx) * 6 + r[..., 1] * 6.28); k = np.clip(1 - q * (1.25 - .55 * et), 0, 1)
    c = mix(rgb(36, 42, 20), mix(rgb(112, 128, 46), rgb(74, 92, 36), r[..., 2]), k ** .7); c = mix(c, rgb(122, 98, 50), (r[..., 3] > .90) * k * .8); c = c * (.70 + .45 * a)[..., None]; cap = brins(n, s + 5, 90, .012, .0004, .40); c = mix(c, rgb(140, 92, 50), cap * .8); save("mousse_source", c, k * .0016 + blur(b, 8) * .010 + blur(a, 12) * .012 + cap * .0008, .90 - k * .22, size=.40, ao_k=.9)


@mat(1.0, "nouvelle matière : fond des bassins, vase, algues, gravier, tessons", 2048)
def fond_source():
    """What lies under the water: pale silt combed by the current, green threads of algae, gravel, sherds of the jars that broke here."""
    n = 2048; s = 17700; a, b, f, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), champ(n, s + 2, 1.2, 40), spectral(n, s + 3, .9, 90); c = mix(rgb(118, 110, 82), rgb(72, 70, 50), a * .6 + b * .4) * (.88 + .2 * f + g_ * .05)[..., None]; u, v = grid(n); rid = .5 + .5 * np.sin((v * 26 + spectral(n, s + 4, 2.6, 2, 24) * .55) * 2 * np.pi); h = b * .004 + a * .005 + rid * .0011
    for nb, p, r0, k_ in ((420, .50, .0120, 1), (3400, .40, .0050, 2), (22000, .34, .0021, 3)):
        d, i = voronoi(n, nb, s + 10 * k_, 1, wobble=.002); r = alea(nb, 4, s + 10 * k_ + 1, i); R_ = r0 * (.6 + .9 * r[..., 1]); k = np.clip(1 - (d[..., 0] / R_) ** 2, 0, 1); q = (r[..., 0] < p * smooth(champ(n, s + 40 + k_, 2.0, 3), .35, .65)) * smooth(k, .05, .3); col = mix(mix(rgb(140, 132, 112), rgb(94, 92, 84), r[..., 2]), rgb(158, 88, 54), (r[..., 3] > .86) * .85); c = mix(c, col * (.8 + .3 * f)[..., None], q * .9); h = h + q * np.sqrt(k) * R_ * .45
    al = np.clip(brins(n, s + 50, 1500, .060, .0011, 1.0) * smooth(champ(n, s + 51, 2.0, 3), .35, .65) + vert(n, s + 52, .34) * .7, 0, 1); c = mix(c, mix(rgb(70, 92, 36), rgb(44, 58, 28), f), al * .72); save("fond_source", c * .82, h + al * .0012, .55 - al * .1, size=1.0, ao_k=.8)


@mat(1.6, "nouvelle matière : eau claire de la source. L'albedo est ce qui flotte (poussière, film, feuilles mortes), son alpha dit où ; à l'état pur l'eau est transparente et teintée", 2048, True)
def eau_source():
    """Clear cold water: hardly anything on it. Small rings that cross each other, a skin of dust pushed to one side, seeds."""
    n = 2048; s = 17800; u, v = grid(n); a, b, f = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), champ(n, s + 2, 1.0, 60); r = np.random.default_rng(s); h = spectral(n, s + 3, 3.2, 2, 14) * .00030 + spectral(n, s + 4, 2.6, 8, 40) * .00006
    for x, y, L, am in zip(r.random(11), r.random(11), r.uniform(.020, .034, 11), r.uniform(.3, 1, 11)):
        q = np.hypot((u - x + .5) % 1 - .5, (v - y + .5) % 1 - .5) * 1.6; R_ = .10 + .16 * am; h = h + am * .00035 * np.sin(q / L * 6.28) * np.exp(-((q - R_ * .6) / (R_ * .45)) ** 2)
    film = smooth(a * .7 + b * .3, .60, .82) * smooth(f, .30, .75) * .34; p, i = voronoi(n, 2600, s + 5, 1, wobble=.002); q = alea(2600, 4, s + 6, i); gr = (q[..., 0] < .10 + .30 * smooth(a, .5, .8)) * (1 - smooth(p[..., 0] * 1.6, .0008 + .0024 * q[..., 1] ** 2, .0014 + .0028 * q[..., 1] ** 2)); br = np.clip(brins(n, s + 7, 60, .016, .0006, 1.6), 0, 1); al = np.clip(film + gr * .9 + br * .9, 0, 1); c = mix(rgb(150, 146, 120), rgb(96, 82, 52), q[..., 2]); c = mix(c, rgb(120, 122, 84), (film > gr) * .7)
    save("eau_source", c, h + gr * .0004 + br * .0004, np.clip(.03 + al * .55, 0, 1), size=1.6, ao_k=0, alpha=al)


# ------------------------------------------------------------------ plants of the water
@mat(.50, "nouvelle matière : filet d'eau qui tombe (alpha = l'écume et les stries, le reste est transparent) ; faire défiler dans le sens de la longueur", 512, True)
def filet_source():
    """Falling water: long streaks of light and a few bubbles, nothing in between."""
    n = 512; s = 17850; a = norm01(spectral(n, s, 2.4, 2, 40, (.05, 1))); b = norm01(spectral(n, s + 1, 2.6, 2, 30, (.09, 1))); f = champ(n, s + 2, 1.6, 20); st = smooth(a, .60, .86) * .75 + smooth(b, .66, .92) * .45; al = np.clip(.02 + st * .34 + smooth(f, .84, .97) * .12, 0, .5); c = mix(rgb(176, 188, 186), rgb(226, 234, 232), np.clip(st, 0, 1)); save("filet_source", c, a * 0, .06 + .06 * st, size=.5, ao_k=0, alpha=al)


@mat(.40, "nouvelle matière : capillaire (fougère des murs mouillés, tiges noires, folioles en éventail ; découpée par l'alpha, deux faces ; planche 2 x 2, le pied en bas)", 2048, True)
def capillaire():
    """Maidenhair fern: hair-thin black stems, leaflets like small fans, some browned."""
    V = ((98, 132, 58), (76, 112, 50), (118, 146, 72)); S_ = ((132, 112, 58), (110, 84, 48))
    def eventail(q, x, y, a, l, col, z):
        r = q.r; n = 9; P = [(x, y)]; am = r.uniform(.85, 1.15)
        for i in range(n + 1):
            t = -am + 2 * am * i / n; R_ = l * (1 + .07 * ((i % 3) - 1)) * (.82 + .18 * math.cos(t)); P.append((x + math.sin(a + t) * R_, y + math.cos(a + t) * R_))
        q.d.polygon([q.p(*p) for p in P], fill=(*col, 255)); q.dh.polygon([q.p(*p) for p in P], fill=z); cl = tuple(min(255, int(c * 1.22 + 10)) for c in col); so = tuple(int(c * .74) for c in col)
        for i in range(1, n + 1):
            q.d.line([q.p(x, y), q.p(x + (P[i + 1][0] - x) * .92, y + (P[i + 1][1] - y) * .92)], fill=(*(cl if i % 2 else so), 255), width=max(1, int(l * .035 * q.M))); 
        for i in range(1, n + 1, 2):
            q.d.line([q.p(*P[i]), q.p(*P[i + 1])], fill=(*so, 255), width=max(1, int(l * .07 * q.M)))
    def touffe(nb, L0, ouvert):
        def f(q):
            r = q.r; F_ = []
            for k in range(nb):
                a0 = (k / (nb - 1) - .5) * 2 * ouvert + r.gauss(0, .08); L = L0 * r.uniform(.70, 1.0) * (1 - .22 * abs(a0)); F_.append((a0, L))
            r.shuffle(F_)
            for m, (a0, L) in enumerate(F_):
                P = q.courbe(.5 + a0 * .03, .005, a0 * .8, L, a0 * .9 + r.uniform(-.25, .25), 26, .03); q.ruban(P, .0052, .0016, (30, 22, 18), 80 + m * 10, False); sec = r.random() < .16
                for j in range(6, 27):
                    t = j / 26; a = math.atan2(P[j][0] - P[j - 1][0], P[j][1] - P[j - 1][1]); sg = 1 if j % 2 else -1
                    if j < 21 and j % 2 == 0 or j < 20 and r.random() < .55:   # side stalks with their own fans
                        l2 = L * .30 * math.sin(math.pi * min(1, .16 + t * .86)) * r.uniform(.8, 1.1); T = q.courbe(*P[j], a + sg * r.uniform(.75, 1.05), l2, -sg * .35, 8, .04); q.ruban(T, .0026, .0010, (36, 26, 20), 90 + m * 10, False)
                        for e in range(2, 9):
                            col = _teinte(r, *S_) if sec or r.random() < .05 else _teinte(r, *V); b = math.atan2(T[e][0] - T[e - 1][0], T[e][1] - T[e - 1][1]); eventail(q, *T[e], b + (1 if e % 2 else -1) * (.95 if e < 8 else .1), .026 * r.uniform(.75, 1.15), col, min(250, 100 + m * 10 + e))
                    elif j > 18:
                        eventail(q, *P[j], a + sg * (.9 if j < 26 else .1), .023 * r.uniform(.8, 1.1), _teinte(r, *S_) if sec else _teinte(r, *V), min(250, 110 + m * 10))
        return f
    planche("capillaire", (touffe(9, .90, .62), touffe(7, .94, .42), touffe(11, .72, .80), touffe(6, .80, .50)), .62, .40, 17901)


@mat(1.2, "nouvelle matière : laurier-rose en novembre, gousses et dernières fleurs (découpé par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def laurier_rose():
    """Oleander: straight shoots, leathery leaves by threes, long dry pods, two late flowers."""
    V = ((66, 84, 48), (84, 100, 60), (54, 72, 44)); S_ = ((138, 124, 66), (120, 96, 56)); forme = lambda t: math.sin(math.pi * min(1, t ** .82)) ** .72
    def rameau(tiges, fleurs):
        def f(q):
            r = q.r
            for m, (x0, a0, L) in enumerate(tiges):
                P = q.courbe(x0, -.005, a0, L, r.uniform(-.35, .35), 24, .02); q.ruban(P, .015, .005, _teinte(r, (112, 98, 72), (94, 96, 62)), 70 + m * 22)
                for k in range(3, 25, 2):
                    t = k / 24; a = math.atan2(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]); l = (.105 + .115 * math.sin(math.pi * min(1, .15 + t * .80))) * r.uniform(.85, 1.1)
                    if t < .30 and r.random() < .55:
                        continue
                    for e in (-1, 1, 0) if (k // 2) % 2 else (-.72, .75):
                        col = _teinte(r, *S_) if r.random() < (.30 if t < .5 else .05) else _teinte(r, *V); q.feuille(*P[k], a + e * r.uniform(.62, 1.02) * (1.15 - .5 * t) + r.gauss(0, .06), l * (1 if e else .72), l * .105, col, forme, 0, 90 + m * 22 + k * 3, 0, e * .16)
                b = math.atan2(P[-1][0] - P[-2][0], P[-1][1] - P[-2][1])
                if fleurs and m in fleurs:
                    for w in range(7):                                         # faded cluster
                        T = q.courbe(*P[-1], b + (w - 3) * .30, r.uniform(.035, .075), 0, 4, .05); q.ruban(T, .004, .003, (120, 104, 74), 200, False)
                        if w in (1, 4, 5):
                            co = _teinte(r, (196, 116, 128), (176, 92, 108))
                            for p in range(5):
                                q.feuille(*T[-1], p * 1.257 + w, .034, .015, co, lambda t: min(1, t * 1.7) ** .8 * (1 - max(0, t - .75) * 2.6), False, 225, 0, .25)
                            q.d.ellipse([*q.p(T[-1][0] - .005, T[-1][1] + .005), *q.p(T[-1][0] + .005, T[-1][1] - .005)], fill=(206, 170, 120, 255))
                        else:
                            q.feuille(*T[-1], b + (w - 3) * .3, .026, .008, (128, 84, 66), lambda t: math.sin(math.pi * min(1, t + .1)), False, 215, 0)
                elif m % 2 == 0:
                    for w in (-1, 1):                                          # pods
                        T = q.courbe(*P[-1], b + w * .28, .15, w * .3, 8, .02); q.ruban(T, .010, .004, _teinte(r, (118, 82, 52), (96, 66, 44)), 205)
        return f
    planche("laurier_rose", (rameau(((.50, .02, .84), (.44, -.34, .66), (.56, .36, .70)), ()), rameau(((.50, -.05, .80), (.56, .30, .72)), (0,)), rameau(((.5, .05, .90), (.42, -.24, .74), (.58, .22, .80), (.38, -.52, .52), (.62, .55, .50)), (3,)), rameau(((.5, 0, .70), (.46, -.42, .56)), ())), .50, 1.2, 18001)


@mat(.60, "nouvelle matière : cresson et lentilles d'eau vus de dessus (découpés par l'alpha ; planche 2 x 2, à plat sur l'eau)", 1024, True)
def cresson():
    """Watercress seen from above, duckweed drifting round it."""
    V = ((62, 92, 38), (84, 112, 46), (48, 74, 34))
    def rosette(q, x, y, R_, z):
        r = q.r; n = r.randint(5, 8); b = r.uniform(0, 6.28)
        for k in range(n):
            a = b + k * 6.283 / n + r.gauss(0, .15); L = R_ * r.uniform(.7, 1.05); T = q.courbe(x, y, a, L, r.uniform(-.4, .4), 5, .04); q.ruban(T, .006, .004, (92, 112, 56), z, False); col = _teinte(r, *V)
            for e, l in ((-1.35, .34), (1.35, .34), (0, .55)):
                p = T[-1] if e == 0 else T[-3]; q.feuille(*p, a + e, R_ * l, R_ * l * .42, tuple(int(c * r.uniform(.9, 1.1)) for c in col), lambda t: math.sqrt(max(0, 1 - (2 * t - 1) ** 2)), False, z + 20, 3)
    def tapis(nb, etendue, lent):
        def f(q):
            r = q.r
            for i in range(lent):
                x, y = .5 + r.gauss(0, .17), .5 + r.gauss(0, .17)
                if .04 < x < .96 and .04 < y < .96:
                    for _ in range(r.randint(1, 3)):
                        e = r.uniform(.0045, .0075); u, v = x + r.gauss(0, .006), y + r.gauss(0, .006); q.d.ellipse([*q.p(u - e, v + e * .8), *q.p(u + e, v - e * .8)], fill=(*_teinte(r, (118, 142, 58), (92, 118, 48)), 255)); q.dh.ellipse([*q.p(u - e, v + e * .8), *q.p(u + e, v - e * .8)], fill=80)
            for i in range(nb):
                a, d = r.uniform(0, 6.28), etendue * math.sqrt(r.random()); x, y = .5 + math.cos(a) * d, .5 + math.sin(a) * d; rosette(q, x, y, r.uniform(.055, .095), 90 + int(120 * i / max(1, nb)))
        return f
    planche("cresson", (tapis(26, .30, 160), tapis(15, .22, 260), tapis(6, .16, 420), tapis(34, .34, 60)), .42, .60, 18101)


# ------------------------------------------------------------------ what the bride left
@mat(1.40, "nouvelle matière : voile de la mariée, mousseline trempée, bordure brodée (posé une fois ; l'alpha est une transparence : à lire en Translucent, ou Masked tramé)", 2048, True)
def voile_mariee():
    """White muslin of a wedding, long in the water: open weave, a border of sequins and silver thread, silt climbing its folds, green at the hem, one hand of henna."""
    n = 2048; s = 18200; u, v = grid(n); a, b, f = champ(n, s, 2.3, 1), champ(n, s + 1, 1.7, 8), spectral(n, s + 2, 1.0, 70); L = 1.40; k = 2 * np.pi * 330; w = spectral(n, s + 3, 2.4, 3, 30) * .0008; tx, ty = .5 + .5 * np.sin((u + w) * k), .5 + .5 * np.sin((v + w) * k); tis = np.maximum(tx ** 2, ty ** 2); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); m = np.where(np.minimum(u, 1 - u) < np.minimum(v, 1 - v), v, u)
    al = .30 + .34 * tis + .06 * f; c = mix(rgb(214, 208, 190), rgb(188, 178, 152), a * .7 + b * .3) * (.90 + .10 * tis)[..., None]; h = tis * .00008; met = np.zeros((n, n), np.float32)
    ourlet = smooth(.012 - e, 0, .002); al = np.maximum(al, ourlet * .86); per = 28; z = (m * per) % 1 - .5; t = (e - .046) / .026
    los = 1 - smooth(np.abs(z) * 2 + np.abs(t), .86, .94); vide = smooth(np.abs(z) * 2 + np.abs(t), .42, .50); fl = np.clip(los * vide + (1 - smooth(np.hypot(z / .15, t / .30), .8, 1.0)), 0, 1); r1 = np.maximum(np.exp(-((e - .016) / .0016) ** 2), np.exp(-((e - .076) / .0016) ** 2)); pts = 1 - smooth(np.hypot(((m * per * 2) % 1 - .5) * L / per / 2, (e - .086) * L) / .0026, .8, 1.1)
    semis = np.zeros((n, n), np.float32); g = 9; gu, gv = (u * g + .5 * (np.floor(v * g) % 2)) % 1 - .5, (v * g) % 1 - .5; rr, th = np.hypot(gu, gv) * L / g, np.arctan2(gv, gu); semis = (1 - smooth(rr, .0085 * (.55 + .45 * np.abs(np.cos(th * 2.5))), .0098 * (.55 + .45 * np.abs(np.cos(th * 2.5))))) * (e > .11)
    br = np.clip(np.maximum.reduce([fl, r1, semis]), 0, 1) * smooth(champ(n, s + 4, 1.4, 14), .12, .30); fil_ = .5 + .5 * np.sin((u + v) * 2 * np.pi * 420); al = np.maximum(al, br * .94); c = mix(c, mix(rgb(198, 190, 168), rgb(150, 140, 116), 1 - fil_), br * .85); h = h + br * (.00045 + fil_ * .00010); pail = np.clip(pts, 0, 1) * smooth(champ(n, s + 5, 1.2, 30), .30, .42); al = np.maximum(al, pail); c = mix(c, rgb(176, 172, 158), pail); met = pail; h = h + pail * .0004
    bas = v + (a - .5) * .5 + (b - .5) * .16; va = smooth(bas, .55, 1.0); c = mix(c, rgb(132, 118, 80), va * .55); c = mix(c, rgb(78, 88, 44), smooth(bas, .92, 1.15) * .55); au = np.exp(-((bas - .56) / .012) ** 2); c = mix(c, rgb(120, 98, 62), au * .40); al = np.clip(al + va * .10, 0, 1)
    x0, y0 = (u - .60) * L + (b - .5) * .006, (.40 - v) * L + (f - .5) * .0010; x, y = x0 * math.cos(.42) + y0 * math.sin(.42), -x0 * math.sin(.42) + y0 * math.cos(.42)
    def seg(ax, ay, bx, by, R0, R1):
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); return np.hypot(x - ax - (bx - ax) * t, y - ay - (by - ay) * t) - (R0 + (R1 - R0) * t)
    su = lambda p, q, k: np.minimum(p, q) - np.maximum(k - np.abs(p - q), 0) ** 2 / (4 * k); ma = su(seg(-.016, .022, -.006, -.034, .0190, .0165), seg(.018, .022, .010, -.030, .0170, .0190), .012)
    for p in ((-.028, .040, -.041, .066, .0088, .0080), (-.043, .072, -.051, .094, .0078, .0062), (-.009, .046, -.013, .078, .0088, .0080), (-.014, .085, -.017, .112, .0080, .0064), (.010, .046, .013, .078, .0085, .0076), (.014, .085, .017, .109, .0076, .0060), (.027, .038, .036, .062, .0076, .0066), (.038, .068, .044, .086, .0065, .0052), (.026, -.018, .050, .006, .0105, .0088), (.055, .012, .068, .030, .0086, .0066)):
        ma = su(ma, seg(*p), .004)
    creux_ = np.exp(-(((x + .002) / .013) ** 2 + ((y - .000) / .015) ** 2)); glisse = sum((1 - smooth(np.abs(x - q - .06 * (y - .10)), .002, .0085)) * smooth(y - .085, 0, .01) * (1 - smooth(y, .12, .19)) for q in (-.048, -.016, .015)); ap = smooth(champ(n, s + 6, 1.5, 16) * .6 + champ(n, s + 8, 1.1, 60) * .4, .28, .62)
    hen = np.clip((1 - smooth(ma, -.0035, .0022)) * (.30 + .70 * ap) * (1 - .75 * creux_) + glisse * ap * .28, 0, 1); hal = (1 - smooth(ma, .0, .026)) * (.6 + .4 * b); c = mix(c, mix(rgb(112, 46, 22), rgb(142, 72, 36), b), hen * .80); c = mix(c, rgb(150, 96, 58), hal * .20 * (1 - hen)); al = np.maximum(al, hen * .72); trou = smooth(blur(champ(n, s + 7, 1.8, 6), 2), .905, .912); al = al * (1 - trou)
    save("voile_mariee", c, h, np.clip(.46 + .2 * (1 - tis) - met * .22 - va * .10, .1, 1), size=L, ao_k=.3, alpha=np.clip(al, 0, 1))


@mat(.12, "nouvelle matière : fèves sèches", 512)
def feves():
    """Skin of dried broad beans: brown, creased, darker at the eye."""
    n = 512; s = 18300; a, b, f = champ(n, s, 2.2, 1), champ(n, s + 1, 1.6, 8), spectral(n, s + 2, 1.0, 40); pl = np.abs(spectral(n, s + 3, 1.8, 4, 40, (1, .35))); c = mix(rgb(150, 104, 62), rgb(98, 62, 36), a * .6 + b * .4) * (1 + f * .05)[..., None]; c = mix(c, rgb(60, 38, 24), smooth(.16 - pl, 0, .16) * .55); save("feves", c, np.clip(pl, 0, 1) * .0006 + f * .00003, .50 + b * .14, size=.12, ao_k=.6)


@mat(1.1, "nouvelle matière : interdiction peinte sur le mur de la source, au pochoir (découpée par l'alpha, posée une fois sur 1,1 x 0,55 m)", 2048, True)
def pochoir_source():
    """Red paint through a zinc stencil, by the town hall: no washing in the drinking basins. Runs, sprayed edges, scaled off by the damp, scratched over."""
    from imprimerie import Etiquette
    n = 2048; w, h = n, n // 2; e = Etiquette(w, h, (0, 0, 0), 181, 2, 0); k = e.encre((0, 0, 0)); k.ar("ممنوع الغسيل", w / 2, 300, 196, .80); k.ar("في أحواض الشرب", w / 2, 710, 150, .80); k.ar("البلدية", w / 2, 930, 74, .85); print(e.controle()); m = np.asarray(k.im.resize((w, h), Image.LANCZOS), np.float32) / 255; a, b, f = (champ(n, 18401 + q, t, l)[:h] for q, (t, l) in enumerate(((2.1, 2), (1.6, 9), (1.0, 70)))); sc = scratches(n, 18405, thr=1.8)[:h]
    ombre = blur(m, 7) * .34 * smooth(f, .45, .85); cou = np.zeros((h, n), np.float32); r = np.random.default_rng(18406); bas = np.argwhere((m[:-3] > .6) & (m[3:] < .3))
    for y, x in bas[r.choice(len(bas), 34, replace=False)]:                     # drips
        L = int(r.gamma(2, 26)); wv = np.cumsum(r.normal(0, .25, L + 1)); q = r.uniform(1.6, 3.4)
        for t in range(L):
            yy = y + t
            if yy < h - 4:
                x0 = int(x + wv[t]); d = q * (1 - .5 * t / L); lo, hi = max(0, int(x0 - d)), min(n, int(x0 + d) + 1); cou[yy, lo:hi] = 1
    al = np.maximum(np.maximum(m, blur(cou, .8) * .9) * (1 - smooth(a * .55 + b * .45 + (f - .5) * .2, .60, .70)) * (1 - np.clip(sc * 1.2, 0, 1)), ombre); al[:6] = al[-6:] = 0; al[:, :6] = al[:, -6:] = 0; C = mix(rgb(146, 40, 28), rgb(108, 38, 28), b); C = mix(C, rgb(124, 84, 66), smooth(a, .45, .75) * .5); full = np.zeros((n, n), np.float32); full[:h] = al; CC = np.zeros((n, n, 3), np.float32); CC[:h] = C; CC[h:] = C; save("pochoir_source", CC, full * .00012, .74, size=1.1, ao_k=0, alpha=np.clip(full, 0, 1))


@mat(1.0, "nouvelle matière : pas mouillés d'une femme, pieds nus (découpés par l'alpha, deux pas par image : le gauche à gauche, le droit à droite, orteils en haut)", 1024, True)
def pas_mouilles():
    """Water left by bare feet on dry stone: pooled under heel and ball, thinning at the arch, one drop beside."""
    n = 1024; u, v = grid(n); x, y = (u - .5), (.5 - v); f, b = champ(n, 18501, 1.1, 60), champ(n, 18502, 1.8, 8); al = np.zeros((n, n), np.float32); h = np.zeros((n, n), np.float32)
    for px, sg, us in ((-.25, 1, 1.0), (.25, -1, .8)):
        q = pied(x, y, px, 0, math.pi / 2, sg, 1.0) + (b - .5) * .006 + (f - .5) * .0022; m = 1 - smooth(q, -.0020, .0012); al = np.maximum(al, m * (.78 + .22 * smooth(-q, .004, .016)) * us); h = np.maximum(h, np.sqrt(np.clip(-q, 0, .006) / .006) * .0006)
    r = np.random.default_rng(18503)
    for _ in range(26):
        cx, cy, R_ = r.uniform(-.44, .44), r.uniform(-.40, .40), r.gamma(2, .0022); q = np.hypot(x - cx, y - cy) - R_; al = np.maximum(al, (1 - smooth(q, -.0008, .0008)) * .8); h = np.maximum(h, np.sqrt(np.clip(-q, 0, R_) / R_) * .0005)
    al[:4] = al[-4:] = 0; al[:, :4] = al[:, -4:] = 0; save("pas_mouilles", np.broadcast_to(rgb(44, 42, 36), (n, n, 3)).astype(np.float32), h, .06 + .10 * f, size=1.0, ao_k=0, alpha=np.clip(al * .72, 0, 1))


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for k, f in [(k, ex.submit(globals()[k])) for k in noms]:
            f.result(); print(k, flush=True)
