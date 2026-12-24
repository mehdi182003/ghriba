"""Everything printed in the house, November 1989: tins, packets, medicines, calendar, newspaper, cement bag, school book, bill, notice, letters. Arabic first, French underneath, as on Algerian goods then; brands are close in spirit to those of the time but invented.
Texts and translations: docs/TEXTES.md. Same sheets and same places as before, so that the objects keep their UVs.

`python pipeline/imprimes.py [name ...]`; `python pipeline/imprimes.py voir name out.png` shows the picture only.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from textures_cuisine import *
from textures_maison import mat as mat_, ecailles
from imprimerie import *
import arabe, lettres

NOMS = []; PI = math.pi


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


def coller(C, R, im):
    x, y, w, h = R; C[y:y + h, x:x + w] = im[:h, :w]


def verso(C, R, Q, papier, k=.16):
    """Blank back of a print already pasted in cell R, laid in cell Q: thin paper, the ink shows through, the wrong way round and out of focus."""
    from skimage.transform import resize
    x, y, w, h = R; a = C[y:y + h, x:x + w][:, ::-1]; encre = np.clip(1 - a.mean(2) / max(1e-3, float(np.percentile(a.mean(2), 80))), 0, 1); X, Y, W_, H_ = Q; e = resize(encre, (H_, W_), anti_aliasing=True).astype(np.float32); e = blur(e, 1.1); p = np.array(papier, np.float32) / 255; C[Y:Y + H_, X:X + W_] = p * (1 - k * e)[..., None]


CREME, NOIR, ROUGE, BLEU, VERT, OCRE = (214, 204, 174), (34, 30, 28), (158, 40, 28), (34, 62, 112), (30, 74, 50), (204, 156, 62)


# ------------------------------------------------------------------ kitchen tins
def b_cafe(w, h):
    """قهوة تيكجدة: coffee pot in front of the Djurdjura, in an oval; the motif comes twice round the tin."""
    e = Etiquette(w, h, (206, 176, 112), 11, 2); q_ = montagnes(440, 130, 5, 3, .9, .10); br, ro, ve = e.encre((70, 26, 18)), e.encre((168, 48, 26)), e.encre((52, 66, 42))
    br.rect(0, 0, w, h); br.blanc(); [br.rect(0, a, w, b) for a, b in ((16, 26), (h - 26, h - 16))]; frise(br, 0, w, 36, 22, "losanges", 32); frise(br, 0, w, h - 58, 22, "losanges", 32)
    for q in (256, 768):
        br.blanc().rond(q, 256, 226, 172); br.plein().rond(q, 256, 218, 164, 4); br.rond(q, 256, 209, 155, 1.5)
        for i in range(3):
            (ve if i < 2 else br).ligne([(q - 150 + j, 164 + q_[i][j] * 60 + i * 8) for j in range(0, 300, 3)], 2.4)
        r = random.Random(3)                                                   # cedars on the ridge
        for i in range(9):
            X = q - 140 + i * 35 + r.uniform(-6, 6); [ve.poly([(X - 12 + j * 3, 214 - j * 7), (X, 205 - j * 7), (X + 12 - j * 3, 214 - j * 7)]) for j in range(3)]
        br.ar("قهوة", q, 304, 84, .82, plume=48); ro.ar_dans("تيكجدة", q - 92, 158, 104, 36, gras=.74); ro.fr("TIKJDA", q + 90, 158, 24, gras=.20)
        br.fr("CAFÉ MOULU", q, 366, 25, gras=.19, esp=.3); br.ar("بن مطحون - 250 غ", q, 394, 18, .62)
        p = [(-26, 26), (-18, -14), (-10, -22), (10, -22), (18, -14), (26, 26)]; X, Y, z = q + 2, 140, .74; ro.poly([(X + a * z, Y + b * z) for a, b in p]); ro.ligne([(X - 14 * z, Y - 6 * z), (X - 46 * z, Y - 22 * z)], 5, True); ro.ligne(cercle(X + 26 * z, Y + 2, 13, 16, -1.5, 1.5), 4); ro.poly([(X - 12, Y - 20), (X, Y - 32), (X + 12, Y - 20)]); ro.rond(X, Y - 33, 3.5)
    for q in (0, 512, 1024):                                                    # between the ovals
        br.blanc().poly(etoile(q, 256, 26, 8, .5)); br.plein().poly(etoile(q, 256, 13, 8, .5))
    return e.tirage()


def b_sucre(w, h):
    e = Etiquette(w, h, (210, 204, 184), 12, 2); bl, ro = e.encre((30, 58, 112)), e.encre((176, 42, 32)); bl.rect(0, 0, w, 74); bl.rect(0, h - 74, w, h); bl.blanc(); frise(bl, 0, w, 22, 30, "dents", 32); frise(bl, 0, w, h - 52, 30, "dents", 32); bl.plein(); ro.rect(0, 80, w, 88); ro.rect(0, h - 88, w, h - 80)
    for q in (256, 768):
        X = q - 118; bl.poly(etoile(X, 218, 92, 8, .62)); bl.blanc().poly(etoile(X, 218, 78, 8, .62)); bl.plein()
        for i, (a, b) in enumerate(((-22, 26), (22, 26), (0, -14))):           # lumps, in perspective
            U, V = X + a, 212 + b; c = 21; ro.poly([(U - c, V - 8), (U, V - 20), (U + c, V - 8), (U, V + 4)]); bl.poly([(U - c, V - 6), (U - 1, V + 6), (U - 1, V + 28), (U - c, V + 16)]); bl.ligne([(U + c, V - 6), (U + 1, V + 6), (U + 1, V + 28), (U + c, V + 16), (U + c, V - 6)], 2.2)
        bl.ar_dans("سكر", q + 98, 272, 236, 96, gras=.82, plume=52, tire=.4); ro.ar("النجمة", q + 214, 146, 36, .72, cote="droite"); ro.fr("EN-NEDJMA", q + 26, 142, 16, gras=.19)
        bl.fr("SUCRE EN MORCEAUX", q, 356, 29, gras=.19); bl.ar_dans("سكر مكعبات - الوزن الصافي 1 كلغ", q, 396, 440, 21, gras=.62)
    return e.tirage()


def b_the(w, h):
    e = Etiquette(w, h, (200, 168, 88), 13, 2); ve, no, ro = e.encre((22, 66, 48)), e.encre((26, 28, 24)), e.encre((168, 40, 30)); ve.rect(0, 0, w, h); ve.blanc(); [ve.rect(0, a, w, b) for a, b in ((14, 22), (h - 22, h - 14))]; frise(ve, 0, w, 30, 18, "chevrons", 20); frise(ve, 0, w, h - 48, 18, "chevrons", 20); ve.plein()
    for q in (256, 768):
        P = [(q - 214, 440), (q - 214, 170)] + cercle(q, 170, 214, 30, PI, 2 * PI, 92) + [(q + 214, 440)]; ve.blanc().poly(P); no.ligne(P + [P[0]], 3); ve.plein(); P2 = [(q - 200, 428), (q - 200, 174)] + cercle(q, 172, 200, 30, PI, 2 * PI, 80) + [(q + 200, 428)]; ve.ligne(P2 + [P2[0]], 6)
        X, Y = q + 108, 226; no.poly([(X - 44, Y + 44), (X - 52, Y + 6), (X - 34, Y - 24), (X + 34, Y - 24), (X + 52, Y + 6), (X + 44, Y + 44)]); no.poly([(X - 30, Y - 28), (X, Y - 62), (X + 30, Y - 28)]); no.rond(X, Y - 66, 7); no.ligne([(X - 48, Y + 22), (X - 72, Y + 4), (X - 78, Y - 26), (X - 90, Y - 32)], 9); no.ligne(cercle(X + 50, Y + 8, 28, 18, -1.6, 1.7), 7); [no.poly([(X + a - 6, Y + 42), (X + a + 6, Y + 42), (X + a, Y + 56)]) for a in (-32, 32)]; no.blanc(); frise(no, X - 40, X + 40, Y + 2, 12, "losanges", 16); no.plein()
        no.ar_dans("شاي أخضر", q - 86, 272, 208, 70, gras=.84, plume=50, mot=1.2); ro.ar("الغزال", q - 62, 180, 36, .74); no.fr("THÉ VERT DE CHINE", q, 332, 26, gras=.19); ro.fr("EL GHAZAL", q, 364, 19, gras=.2); no.ar("نخب أول - 200 غ", q, 406, 19, .62); ro.fr("3505", q - 168, 412, 17); ro.fr("3505", q + 168, 412, 17)
    return e.tirage()


def b_huile(w, h):
    e = Etiquette(w, h, (198, 164, 78), 14, 2); ro, ve, vi = e.encre((168, 44, 24)), e.encre((38, 66, 34)), e.encre((46, 28, 42)); ve.rect(0, 0, w, 92); ve.rect(0, h - 92, w, h); ve.blanc(); frise(ve, 0, w, 26, 40, "losanges", 64); frise(ve, 0, w, h - 66, 40, "losanges", 64); ve.plein(); ro.rect(0, 100, w, 110); ro.rect(0, h - 110, w, h - 100)
    for q in (256, 768):
        ro.ar_dans("زيت الزيتون", q, 226, 392, 96, gras=.84, plume=50, mot=1.1); ve.fr("HUILE D'OLIVE", q, 314, 38, gras=.20)
        X, Y = q, 478; ve.rond(X, Y, 142, 138); ve.blanc().rond(X, Y, 132, 128); ve.plein(); soleil(ro, X, Y + 20, 46, 118, 30, .5); ve.poly([(X - 128, Y + 34)] + [(X - 128 + i, Y + 40 - 26 * math.sin(i * .018) - 8 * math.sin(i * .06)) for i in range(0, 257, 8)] + cercle(X, Y, 131, 24, .15, PI - .15, 127)); ve.blanc(); [ve.ligne([(X - 116, Y + 58 + i * 15), (X - 40, Y + 50 + i * 15), (X + 40, Y + 56 + i * 15), (X + 116, Y + 48 + i * 15)], 2.4) for i in range(4)]; ve.plein()
        r = random.Random(9); ve.poly([(X - 20, Y + 62), (X - 9, Y + 20), (X - 24, Y - 12), (X - 14, Y - 16), (X, Y + 6), (X + 15, Y - 18), (X + 24, Y - 12), (X + 9, Y + 20), (X + 22, Y + 62)])
        for i in range(210):
            a, b = r.uniform(0, 2 * PI), math.sqrt(r.random()); ve.poly(feuille(X + 80 * b * math.cos(a), Y - 46 + 48 * b * math.sin(a), 15, r.uniform(0, 6.3), .17))
        for i in range(16):
            a, b = r.uniform(0, 2 * PI), math.sqrt(r.random()); vi.rond(X + 74 * b * math.cos(a), Y - 44 + 44 * b * math.sin(a), 4, 5.2)
        ro.ar_dans("معصرة القرية", q, 676, 380, 50, gras=.76); ve.fr("MOULIN DU VILLAGE", q, 732, 25, gras=.19); ve.ar_dans("العصرة الأولى على البارد", q, 788, 380, 30, gras=.62); ve.fr("PREMIÈRE PRESSION À FROID", q, 822, 14, gras=.17)
        ro.rect(q - 124, 838, q + 124, 902, 10); ro.blanc().ar_dans("5 لترات", q + 38, 882, 142, 32, gras=.68); ro.fr("5 L", q - 84, 884, 28, gras=.2); ro.plein()
    for q in (0, 512, 1024):
        rameau(ve, vi, q, 860, 700, -PI / 2, 13, .10 if q else -.10, .10, 5, True, 5 + q)
    return e.tirage()


def b_sel(w, h):
    e = Etiquette(w, h, (206, 202, 186), 15, 2); bl, ro = e.encre((26, 78, 128)), e.encre((172, 44, 32)); q_ = montagnes(w, 60, 8, 1)[0]; bl.rect(0, 0, w, 56); bl.rect(0, h - 40, w, h); bl.blanc(); frise(bl, 0, w, 16, 24, "damier", 32); bl.plein()
    for i in range(7):                                                         # the salt lake, in lines
        bl.ligne([(x, h - 52 - i * 9 + 1.6 * math.sin(x * .05 + i)) for x in range(0, w + 1, 8)], 2.6 - i * .28)
    for q in (256, 768):
        bl.ar_dans("ملح الطعام", q + 56, 176, 318, 82, gras=.84, plume=50, mot=1.2); ro.ar("الشط", q - 180, 122, 36, .74); ro.fr("ECH-CHOTT", q - 180, 158, 13, gras=.2); bl.fr("SEL DE TABLE", q - 100, 262, 26, gras=.2); bl.ar_dans("مكرر - 1 كلغ", q + 140, 260, 170, 26); ro.poly([(q - 222, 204), (q - 180, 178), (q - 138, 204)])
    return e.tirage()


def b_allumettes(w, h):
    e = Etiquette(w, h, (212, 176, 88), 16, 2); ro, no = e.encre((178, 40, 24)), e.encre((36, 24, 20)); ro.rect(0, 0, w, 262); ro.blanc().rect(16, 16, w - 16, 246, 12); ro.plein().rect(26, 26, w - 26, 236, 8, 4); soleil(ro, 150, 140, 40, 88, 20, .5); X, Y = 150, 176
    no.poly([(X - 17, Y), (X - 30, Y - 26), (X - 10, Y - 68), (X + 1, Y - 42), (X + 16, Y - 62), (X + 28, Y - 24), (X + 16, Y)]); no.blanc().poly([(X - 7, Y - 3), (X - 12, Y - 18), (X, Y - 34), (X + 12, Y - 16), (X + 7, Y - 3)]); no.plein().rect(X - 5, Y - 2, X + 5, Y + 40)
    no.ar("الشعلة", 414, 122, 72, .84, plume=50); no.fr("ECH-CHOULA", 414, 168, 22, gras=.2); ro.ar("كبريت أمان - 45 عودا", 414, 206, 18, .64); no.fr("ALLUMETTES DE SÛRETÉ", 414, 226, 9, gras=.16); no.rect(0, 264, w, 374); return e.tirage()


def b_levure(w, h):
    e = Etiquette(w, h, (214, 192, 132), 17, 2); ro, ma = e.encre((172, 48, 30)), e.encre((66, 38, 24)); ro.rect(14, 14, w - 14, h - 14, 10, 7); ro.rect(26, 26, w - 26, 108); ro.blanc().ar_dans("خميرة كيميائية", w / 2, 80, 306, 42, gras=.74, mot=1.2); ro.plein(); X, Y = w / 2, 210
    ma.poly([(X - 74, Y + 44)] + cercle(X, Y + 4, 82, 24, PI, 2 * PI, 58) + [(X + 74, Y + 44)]); ma.blanc(); [ma.ligne([(X + i * 26, Y - 36 + abs(i) * 7), (X + i * 22 + 4, Y + 30)], 3) for i in range(-2, 3)]; ma.plein().rect(X - 92, Y + 46, X + 92, Y + 54, 4); ma.fr("LEVURE CHIMIQUE", X, 306, 23, gras=.19); ro.fr("11 G", X - 66, 348, 26, gras=.2); ro.ar("11 غ", X + 66, 348, 30, .66); return e.tirage()


def b_semoule(w, h):
    e = Etiquette(w, h, (190, 174, 136), 18, 2, 1.6); ro, bl = e.encre((150, 40, 26), .86), e.encre((40, 58, 96), .84); ro.rect(0, 30, w, 46); ro.rect(0, h - 46, w, h - 30); bl.rect(0, 54, w, 58); bl.rect(0, h - 58, w, h - 54); epi(bl, 156, 262, 140, -PI / 2 - .30, 9); epi(bl, 192, 262, 140, -PI / 2 + .30, 9)
    ro.ar("سميد ممتاز", 660, 194, 108, .86, plume=50, mot=1.2); bl.fr("SEMOULE SUPÉRIEURE", 660, 296, 38, gras=.2); bl.fr("DE BLÉ DUR", 660, 344, 28, gras=.19); ro.ar("السنبلة", 976, 424, 52, .76, cote="droite"); ro.fr("ES-SOUNBOULA", 746, 420, 18, gras=.2, cote="droite"); ro.ar("25 كلغ", 440, 420, 46, .74); bl.ar_dans("يحفظ في مكان جاف", 170, 430, 270, 24); return e.tirage()


@mat(1.0, "nouvelle matière : boîtes en fer, bidon d'huile, allumettes (planche d'étiquettes)", 2048, True)
def boites_fer():
    """Lithographed tins: the prints above, then varnish gone yellow, rust, dents and rubbed corners on top."""
    n = 2048; R = BOITES; im = np.full((n, n, 3), (150 / 255, 146 / 255, 134 / 255), np.float32)
    for k, f in dict(cafe=b_cafe, sucre=b_sucre, the=b_the, huile=b_huile, sel=b_sel, allumettes=b_allumettes, levure=b_levure, semoule=b_semoule).items():
        coller(im, R[k], f(*R[k][2:]))
    c = im * .90; a = champ(n, 11701, 2.3, 2); c = mix(c, c * rgb(230, 204, 150), a * .7); g_ = spectral(n, 11702, 1.0, 100); sc = scratches(n, 11703, thr=2.0); nu, rim = ecailles(n, 11704, .10, taille=1.0); ro = champ(n, 11707, 1.2, 50); c = mix(c, rgb(140, 136, 128), np.clip(sc * .7, 0, 1) * .6); c = mix(c, mix(rgb(112, 58, 28), rgb(62, 36, 24), ro), nu * .9); gr = smooth(champ(n, 11708, 1.9, 5), .55, .95); c = mix(c, rgb(84, 62, 32), gr * .38)
    lab = np.zeros((n, n), np.float32)
    for k in ("semoule", "levure", "allumettes"):                              # paper and sacking, not tin
        x, y, w, h = R[k]; lab[y:y + h, x:x + w] = 1
    fr_ = smooth(champ(n, 11709, 1.3, 40), .74, .90); pa = mix(im * rgb(222, 200, 156), rgb(196, 178, 138), fr_ * .55); c = mix(c, pa, lab); save("boites_fer", c, g_ * .00001 - sc * .00004 * (1 - lab) - nu * (1 - lab) * .00010, .30 + gr * .24 + nu * .3 * (1 - lab) + lab * .4, np.clip(sc * .5, 0, 1) * (1 - lab) * (1 - nu), size=1.0, ao_k=.3)



# ------------------------------------------------------------------ washroom
def l_lessive(w, h):
    e = Etiquette(w, h, (212, 208, 194), 21, 3); bl, ro, ja = e.encre((28, 72, 134)), e.encre((184, 40, 34)), e.encre((222, 178, 62)); bl.rect(0, 0, w, h); X, Y = w / 2, 246
    bl.blanc().poly(etoile(X, Y, 214, 12, .80)); bl.plein().poly(etoile(X, Y, 196, 12, .80)); bl.blanc()
    for r0, n in ((174, 1),):                                                  # snowflake behind the name
        for i in range(6):
            a = i * PI / 3; bl.ligne([(X, Y), (X + r0 * math.sin(a), Y - r0 * math.cos(a))], 5); [bl.ligne([(X + r0 * q * math.sin(a), Y - r0 * q * math.cos(a)), (X + r0 * q * math.sin(a) + 38 * math.sin(a + s_ * .9), Y - r0 * q * math.cos(a) - 38 * math.cos(a + s_ * .9))], 4) for q in (.58, .78) for s_ in (-1, 1)]
    bl.poly([(0, Y - 62), (w, Y - 88), (w, Y + 66), (0, Y + 92)]); bl.plein(); ro.poly([(0, Y - 54), (w, Y - 80), (w, Y + 58), (0, Y + 84)]); ro.blanc().ar("ثلج", X + 40, Y + 24, 96, .88, plume=52, tire=.8); ro.fr("THELDJ", 86, Y + 40, 22, gras=.21); ro.plein(); bl.blanc().ar("جديد", 60, 60, 34, .74, cote="gauche"); bl.fr("NOUVEAU", w - 66, 56, 17, gras=.2, cote="droite"); bl.ar_dans("مسحوق الغسيل", X, 504, 404, 50, gras=.76, mot=1.2); bl.fr("POUDRE À LAVER", X, 566, 25, gras=.19); bl.plein(); bl.blanc().rect(0, 590, w, h); bl.plein(); ro.rect(0, 590, w, 594)
    bl.ar("يغسل أكثر بياضا", w - 22, 622, 17, .66, cote="droite"); bl.fr("500 G", 22, 624, 17, gras=.2, cote="gauche"); bl.ar("500 غ", 154, 622, 17, .68)
    return e.tirage()


def l_lessive_cote(w, h):
    e = Etiquette(w, h, (212, 208, 194), 22, 3); bl, ro = e.encre((28, 72, 134)), e.encre((184, 40, 34)); bl.rect(0, 0, w, 96); bl.blanc().ar("ثلج", w / 2, 66, 46, .84, plume=52, tire=.6); bl.plein(); ro.ar_dans("طريقة الاستعمال", w / 2, 128, 138, 16, gras=.72); menu(bl, 10, w - 10, 146, 330, 10.5, 1, "للغسل باليد يذاب نصف كوب من المسحوق في عشر لترات من الماء الساخن ثم ينقع الغسيل ساعة كاملة قبل الدعك ويشطف مرتين بالماء البارد")
    ro.fr("MODE D'EMPLOI", w / 2, 366, 9, gras=.2); [bl.fr_dans(t, w / 2, 386 + i * 15, w - 24, 6.5, gras=.15) for i, t in enumerate(("UN DEMI-VERRE POUR 10 L", "D'EAU CHAUDE. LAISSER", "TREMPER UNE HEURE.", "FROTTER, RINCER DEUX FOIS."))]; bl.rect(30, 470, w - 30, 474); bl.ar_dans("يحفظ بعيدا عن الأطفال", w / 2, 506, 140, 12, gras=.66); bl.ar_dans("صنع في الجزائر", w / 2, 542, 120, 14, gras=.68); bl.fr("FABRIQUÉ EN ALGÉRIE", w / 2, 566, 7, gras=.17); ro.fr("LOT 0889", w / 2, 606, 11, gras=.17)
    return e.tirage()


def l_javel(w, h):
    e = Etiquette(w, h, (210, 208, 188), 23, 3); ja, ve, ro = e.encre((218, 184, 72)), e.encre((22, 88, 66)), e.encre((180, 38, 30)); ve.rect(0, 0, w, 104); ve.blanc().ar("ناصع", w - 34, 74, 58, .82, plume=50, cote="droite"); ve.fr("NASSAA", 36, 72, 30, gras=.21, cote="gauche"); ve.plein()
    for i in range(5):
        ve.ligne([(x, 122 + i * 7 + 3 * math.sin(x * .045 + i * .5)) for x in range(0, w + 1, 5)], 2.4 - i * .3)
    ve.ar_dans("ماء جافيل", w / 2, 236, 372, 84, gras=.86, plume=50, mot=.9); ve.fr("EAU DE JAVEL", w / 2 - 36, 318, 29, gras=.2); ro.rond(w - 54, 296, 30); ro.blanc().fr("12°" if "°" in lettres.LETTRES else "12", w - 54, 306, 21, gras=.2); ro.plein(); ja.rect(0, 336, w, h); ro.poly([(20, h - 14), (54, 346), (88, h - 14)]); ro.blanc(); ro.rect(50, 368, 58, 390); ro.rond(54, 398, 4); ro.plein()
    ro.ar("خطر - لا يشرب", w / 2 + 46, 374, 27, .72); ro.fr("DANGER - NE PAS BOIRE", w / 2 + 46, 406, 12, gras=.2); return e.tirage()


def l_dentifrice(w, h):
    e = Etiquette(w, h, (212, 208, 194), 24, 3); ro, bl = e.encre((180, 38, 40)), e.encre((32, 70, 122)); ro.rect(0, 0, 210, h); ro.poly([(210, 0), (258, 0), (210, h)]); bl.poly([(268, 0), (282, 0), (226, h), (212, h)]); ro.blanc().ar("لؤلؤة", 112, 104, 62, .82, plume=52, tire=.3); ro.fr("LOULOUA", 104, 158, 20, gras=.2); ro.plein()
    bl.ar_dans("معجون الأسنان", 492, 88, 400, 58, gras=.76, mot=1.2); bl.fr("PÂTE DENTIFRICE" if "Â" in lettres.LETTRES else "PATE DENTIFRICE", 486, 146, 21, gras=.19); ro.ar("بالفلور", 656, 176, 22, .7); ro.fr("AU FLUOR", 552, 176, 12, gras=.2); bl.ar("75 مل", 330, 178, 21, .64); return e.tirage()


def l_poudre(w, h):
    e = Etiquette(w, h, (216, 178, 164), 25, 3); br, ro = e.encre((112, 44, 52)), e.encre((186, 82, 84)); X, Y = w / 2, h / 2; br.rond(X, Y, 190, e=5); br.rond(X, Y, 178, e=1.6); [br.rond(X + 184 * math.cos(i * PI / 24), Y + 184 * math.sin(i * PI / 24), 2.6) for i in range(48)]
    for k, (r0, n) in enumerate(((44, 7), (30, 6), (17, 5))):                   # rose
        for i in range(n):
            a = i * 2 * PI / n + k * .5; ro.rond(X + r0 * .62 * math.cos(a), 128 + r0 * .56 * math.sin(a), r0 * .52)
        ro.blanc(); [ro.ligne(cercle(X + r0 * .62 * math.cos(i * 2 * PI / n + k * .5), 128 + r0 * .56 * math.sin(i * 2 * PI / n + k * .5), r0 * .52, 16, i * 2 * PI / n + k * .5 - 1.3, i * 2 * PI / n + k * .5 + 1.3), 1.8) for i in range(n)]; ro.plein()
    br.poly(feuille(X - 34, 148, 60, 2.7, .2)); br.poly(feuille(X + 34, 148, 60, .44, .2)); br.ar("وردة", X, 230, 52, .82, plume=50, tire=.3); br.fr("OUARDA", X, 278, 16, gras=.2); ro.ar("بودرة الوجه", X, 316, 25, .66); br.fr("POUDRE DE RIZ", X, 346, 13, gras=.18); return e.tirage(.9)


def l_ghassoul(w, h):
    e = Etiquette(w, h, (186, 160, 118), 26, 3, 1.6); br, ro = e.encre((78, 48, 28), .9), e.encre((160, 56, 32), .88); br.rect(14, 14, w - 14, h - 14, e=5); frise(br, 28, w - 28, 28, 26, "losanges", 29); frise(br, 28, w - 28, h - 54, 26, "losanges", 29); ro.ar("غسول", w / 2, 148, 74, .86, plume=50, tire=.2); br.fr("GHASSOUL", w / 2, 222, 28, gras=.2); br.ar_dans("طين طبيعي للشعر والبشرة", w / 2, 258, 320, 24, gras=.64); br.fr_dans("ARGILE POUR LES CHEVEUX", w / 2, 290, 320, 14, gras=.17); ro.ar("250 غ", w / 2 + 60, 328, 25, .68); ro.fr("250 G", w / 2 - 62, 328, 18, gras=.2); return e.tirage(.9)


def l_savon(w, h):
    e = Etiquette(w, h, (170, 160, 104), 27, 3, 0); f, c = e.encre((104, 100, 52), .75, (0, 0)), e.encre((196, 188, 134), .7, (1.6, 1.6))      # hollow stamp: dark letters, light lip below
    for a in (f, c):
        a.rect(20, 16, w - 20, h - 16, 14, 5); a.ar("صابون", w / 2, 104, 56, .84, plume=50, tire=.2); a.fr("72", 60, 160, 28, gras=.2); a.fr("72", w - 60, 160, 28, gras=.2); a.ar("زيت الزيتون", w / 2, 176, 27, .7)
    e.boites.clear(); b = e.encre((132, 126, 74), .62, (.4, .4)); b.im.paste(f.im); return e.tirage(.3)


def l_allumettes_eau(w, h):
    a = b_allumettes(640, 262)[:262]; return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255


@mat(1.0, "nouvelle matière : étiquettes et emballages de la salle d'eau (planche)", 2048, True)
def papiers_eau():
    """Packets and labels of the washroom. Every brand is invented."""
    n = 2048; from textures_eau import PAPIERS_E as P; c = np.full((n, n, 3), (150 / 255, 118 / 255, 76 / 255), np.float32)
    for k, f in dict(lessive=l_lessive, lessive_cote=l_lessive_cote, javel=l_javel, dentifrice=l_dentifrice, poudre=l_poudre, ghassoul=l_ghassoul, savon=l_savon, allumettes=l_allumettes_eau).items():
        coller(c, P[k], f(*P[k][2:]))
    a, b, f = champ(n, 14261, 2.0, 5), champ(n, 14262, 1.7, 14), spectral(n, 14263, .9, 80); c = c * (1 + f * .02)[..., None]; c = mix(c, rgb(150, 128, 88), .10 + smooth(a, .5, .95) * .28); c = mix(c, rgb(66, 58, 40), smooth(b, .72, .92) * .35); fro = smooth(champ(n, 14264, 1.2, 40), .80, .92); c = mix(c, rgb(186, 174, 146), fro * .5); save("papiers_eau", c, f * .00002 + (a - .5) * .0004, .60 + a * .15, size=1.0, ao_k=.2)



# ------------------------------------------------------------------ calendar
@mat(.40, "nouvelle matière : calendrier de novembre 1989 (posé une fois)", 2048, True)
def calendrier_1989():
    """November 1989, 27 x 40 cm in the left of the sheet, given away by the mill. Read from right to left, the week starts on Saturday, Friday is the day of rest. Days are crossed out until the 17th; the 21st is ringed."""
    n = 2048; W, H = int(.27 / .40 * n), n; e = Etiquette(W, H, (212, 200, 166), 41, 2, 1.8); ci, ja, br, ve, ro, no = e.encre((224, 158, 84), .9), e.encre((206, 120, 52), .9), e.encre((132, 74, 42), .9), e.encre((48, 74, 44), .92), e.encre((170, 40, 28)), e.encre((40, 34, 32)); vc = e.encre((156, 154, 84), .92); x0, y0, l, h = 60, 70, W - 120, 750
    ci.rect(x0, y0, x0 + l, y0 + h); g = np.linspace(.75, .0, 430)[:, None] * np.ones((1, l)); ja.trame(g, x0, y0, 7, 30); soleil(ja, W * .30, 330, 92, 190, 32, .5); ci.blanc().rond(W * .30, 330, 78); ci.plein(); ro.rond(W * .30, 330, 74); q = montagnes(l, h, 77, 4, .74, .34)
    crete(ja, q[0], x0, y0, l, h); crete(br, q[1], x0, y0, l, h); br.trame((np.arange(h)[:, None] / h > q[0][None]) * .30, x0, y0, 7, 15); r = random.Random(12)
    for i in range(30):                                                        # the village, on its ridge
        X = x0 + l * .54 + i * 15 + r.uniform(-6, 6); j = int(X - x0); Y = y0 + h * min(1, q[1][min(l - 1, j)]) + 6 + r.uniform(0, 26); a, b = r.uniform(26, 46), r.uniform(20, 34); ci.rect(X, Y - b, X + a, Y); br.blanc().rect(X, Y - b, X + a, Y); br.plein().poly([(X - 5, Y - b), (X + a * .5, Y - b - 12), (X + a + 5, Y - b)]); ja.blanc().rect(X, Y - b, X + a, Y); ja.plein(); br.rect(X + a * .3, Y - b * .62, X + a * .3 + 6, Y - b * .28)
    crete(ve, q[2], x0, y0, l, h); [ja.poly(feuille(x0 + r.random() * l, y0 + h * .97, 1, 0)) for _ in range(1)]; ve.blanc()
    for k in range(9):                                                         # terraces
        ve.ligne([(x0 + i, y0 + h * (q[2][i] + .035 + k * .034) + 8 * math.sin(i * .011 + k * .8)) for i in range(0, l, 6)], 3.4)
    ve.plein()
    for k, (tx, ty, z) in enumerate(((W * .70, 742, 1.25), (W * .20, 790, .85), (W * .47, 800, .6))):          # olive trees
        no.poly([(tx + a * z, ty + b * z) for a, b in ((-34, 60), (-15, -10), (-54, -100), (-34, -106), (2, -40), (38, -118), (60, -108), (24, 0), (40, 60))])
        for i in range(int(900 * z)):
            a, b = r.uniform(0, 2 * PI), math.sqrt(r.random()); X, Y = tx + math.cos(a) * b * 176 * z, ty - 176 * z + math.sin(a) * b * 104 * z; (no if i < 420 * z else vc if r.random() < .55 + .4 * (Y < ty - 190 * z) else no).poly(feuille(X, Y, 34 * z, r.uniform(0, 2 * PI), .15))
    for a in e.encres:                                                         # everything outside the picture is left clean, then its frame
        a.blanc(); a.rect(0, 0, W, y0 - 1); a.rect(0, y0 + h, W, H); a.rect(0, 0, x0 - 1, H); a.rect(x0 + l, 0, W, H); a.plein()
    ve.rect(x0 - 10, y0 - 10, x0 + l + 10, y0 + h + 10, e=6); no.ar("معصرة القرية", W / 2, 44, 29, .74, mot=1.3)
    ro.ar("نوفمبر", W - 66, 966, 104, .84, plume=50, cote="droite"); no.fr("1989", W / 2, 968, 84, gras=.19); ro.fr("NOVEMBRE", 66, 938, 50, gras=.2, cote="gauche", etroit=.92); no.ar("ربيع الثاني - جمادى الأولى 1410", 66, 990, 23, .62, cote="gauche"); X = lambda i: W - 60 - (W - 120) * (i + .5) / 7; Y = lambda j: 1240 + j * 126; ve.rect(60, 1022, W - 60, 1120); ve.blanc()
    for i, (a, b) in enumerate((("السبت", "SAM"), ("الأحد", "DIM"), ("الإثنين", "LUN"), ("الثلاثاء", "MAR"), ("الأربعاء", "MER"), ("الخميس", "JEU"), ("الجمعة", "VEN"))):
        ve.ar_dans(a, X(i), 1070, 150, 33, gras=.7); ve.fr(b, X(i), 1108, 17, gras=.18)
    ve.plein(); dim = lambda q_: ((q_ + 3) % 7, (q_ + 3) // 7)                  # the 1st was a Wednesday
    for j in range(1, 6):
        no.ligne([(60, 1132 + j * 126), (W - 60, 1132 + j * 126)], 1.6)
    for d_ in range(1, 31):
        i, j = dim(d_); (ro if i == 6 or d_ == 1 else no).fr(str(d_), X(i) + 14, Y(j), 72, gras=.17); hj = d_ + 1 if d_ < 29 else d_ - 28; no.fr(str(hj), X(i) - 62, Y(j) - 54, 17, gras=.13)         # small: day of the hijri month
    ro.ar("1 نوفمبر - عيد الثورة", W - 66, 1884, 30, .66, cote="droite"); ro.fr("FÊTE DE LA RÉVOLUTION", 66, 1882, 19, gras=.18, cote="gauche"); no.rect(60, 1908, W - 60, 1911); ve.ar("نعصر زيتونكم ليلا ونهارا", W - 66, 1964, 40, .70, cote="droite"); ve.fr("MOULIN À HUILE DU VILLAGE", 66, 1962, 24, gras=.19, cote="gauche"); no.fr("IMP. DES CRÊTES - 1988", 66, 2018, 12, gras=.15, cote="gauche")
    C = np.full((n, n, 3), 0, np.float32); C[:] = np.array((212, 200, 166)) / 255; C[:, :W] = e.tirage(.9); r = np.random.default_rng(8); enc = Image.new("L", (n, n)); z = ImageDraw.Draw(enc)
    for q_ in range(1, 18):
        i, j = dim(q_); x, y = X(i) + 8, Y(j) - 36; a = r.uniform(.85, 1.15); main_levee(z, [(x - 58 * a, y - 46), (x + r.normal(0, 4), y), (x + 56, y + 50 * a)], 7, 235, r, 2.5); main_levee(z, [(x + 54, y - 50 * a), (x, y + r.normal(0, 4)), (x - 56 * a, y + 48)], 7, 235, r, 2.5)
    i, j = dim(21); x, y = X(i) + 10, Y(j) - 36; [main_levee(z, [(x + (80 + 5 * t) * math.cos(t), y + (60 + 3 * t) * math.sin(t)) for t in np.linspace(p, p + 6.9, 40)], 8, 255, r, .8) for p in (.4, 1.5)]
    c = C; m = np.asarray(enc, np.float32) / 255; c = mix(c, rgb(38, 52, 104), m * (.72 + .25 * champ(n, 11723, 1.2, 40))); a = champ(n, 11721, 2.4, 1); c = mix(c, c * rgb(236, 208, 150), .30 + a * .5); ta = champ(n, 11724, 2.6, 2); an = np.exp(-((ta - .70) / .010) ** 2) * .7 + smooth(ta, .70, .78) * .25; c = mix(c, rgb(120, 78, 36), an * .55); g = np.clip(spectral(n, 11725, .6, 160) - 3.0, 0, 1); c = mix(c, rgb(70, 50, 30), g * .7)
    f = spectral(n, 11726, 1.2, 80); on = spectral(n, 11727, 2.8, 2, 14); save("calendrier_1989", c * (1 + f * .012)[..., None], f * .000012 + on * .00035 - m * .00006, .80 - an * .15, size=.40, ao_k=.3)


# ------------------------------------------------------------------ cement
@mat(.66, "nouvelle matière : sac de ciment en papier kraft (imprimé, mouillé, séché)", 1024)
def sac_papier():
    """Kraft paper of a cement bag, two inks, soaked and dried a hundred times. The print sits in the middle of the sheet."""
    n = 1024; a, b, f = champ(n, 12681, 2.3, 2), champ(n, 12682, 1.7, 7), spectral(n, 12683, 1.0, 60); c = mix(rgb(158, 142, 114), rgb(122, 108, 86), a) * (1 + f * .035)[..., None]; pli = np.zeros((n, n), np.float32)
    for k in range(4):
        q = spectral(n, 12684 + k, 1.9, 2, 40); pli = np.maximum(pli, np.exp(-(np.abs(q) / .055) ** 1.4) * smooth(champ(n, 12690 + k, 2.0, 3), .35, .75))
    e = Etiquette(n, n, (0, 0, 0), 42, 2, 2.5); bl, ro = e.encre((46, 66, 104)), e.encre((140, 48, 32)); bl.rect(70, 300, n - 70, 318); bl.rect(70, 716, n - 70, 734); bl.poly([(90, 560), (182, 372), (226, 452), (256, 408), (330, 560)]); bl.blanc().poly([(182, 392), (206, 446), (190, 438), (180, 454), (168, 440), (156, 448)]); bl.plein(); ro.rect(90, 572, 330, 588); bl.ar("إسمنت", 660, 466, 122, .94, plume=50); bl.fr("CIMENT", 640, 596, 70, gras=.22, esp=.3); ro.ar("الجبل", 210, 652, 50, .8); ro.fr("EL DJEBEL", 210, 704, 18, gras=.2); bl.fr("CPA 325", 512, 676, 40, gras=.2); bl.ar("50 كلغ", 830, 676, 52, .74); print(e.controle())
    t = np.stack([np.asarray(q.im.resize((n, n), Image.LANCZOS), np.float32) / 255 for q in e.encres]); us = (1 - smooth(b, .58, .72) * .70) * (1 - pli * .8) * (1 - .25 * smooth(f, .6, 1.6))
    for m, col in zip(t, ((46, 66, 104), (140, 48, 32))):
        c = mix(c, rgb(*col), blur(m, .7) * us * .78)
    c = mix(c, rgb(184, 172, 148), pli * .45); w = smooth(b, .60, .85); c = mix(c, rgb(96, 88, 76), w * .45); g = smooth(champ(n, 12695, 1.5, 12), .62, .85); c = mix(c, rgb(150, 148, 142), g * .45); save("sac_papier", c, pli * .0016 + f * .00004 + a * .0010, .86, size=.66, ao_k=.5)



# ------------------------------------------------------------------ newspaper
@mat(.82, "nouvelle matière : journal du 15 novembre 1989 (posé une fois, double page de 82 x 57 cm, dans le bas de l'image)", 2048, True)
def journal_1989():
    """Outside sheet of an invented evening paper in Arabic, Wednesday 15 November 1989: front page on the left half, back page with the death notices on the right half. Translations in docs/TEXTES.md."""
    n = 2048; H = int(n * 57 / 82); e = Etiquette(n, H, (255, 255, 255), 61, 2); k = e.encre((0, 0, 0), 1); r = random.Random(14221); m = n // 2; A = k.ar; D = k.ar_dans
    def colonne(xd, y, w, h, corps, t=None, g=0):                              # column whose right side is xd
        return menu(k, xd - w, xd, y, y + h, corps, r.randrange(10 ** 6), t)
    x0, x1 = 44, m - 44; w = x1 - x0; A("صوت القمم", x1 - 6, 112, 84, .90, plume=50, tire=.75, mot=1.3, cote="droite"); k.rect(x0, 40, x0 + 178, 134, e=3); D("جريدة مسائية", x0 + 89, 76, 150, 24, gras=.66); D("الثمن 1,50 دج", x0 + 89, 116, 150, 22, gras=.62); k.rect(x0, 158, x1, 162); A("الأربعاء 15 نوفمبر 1989 - 16 ربيع الثاني 1410", x1, 188, 19, .62, cote="droite"); A("العدد 4127 - السنة الرابعة عشرة", x0, 188, 17, .6, cote="gauche"); k.rect(x0, 204, x1, 206)
    D("سقوط جدار برلين", (x0 + x1) / 2, 278, w * .84, 66, gras=.94, plume=50, mot=1.4); D("الآلاف يعبرون منذ ليلة الخميس في مشاهد لا تصدق", (x0 + x1) / 2, 344, w * .84, 26, gras=.68); cw = (w - 3 * 22) // 4; X = [x1 - i * (cw + 22) for i in range(4)]
    a, b = int(X[2] - cw), int(X[1]); pw, ph = b - a, 312; y_ = 372; G = np.zeros((ph, pw), np.float32); yy, xx = np.mgrid[0:ph, 0:pw]; G[:] = .86 - .25 * np.exp(-((xx - pw * .7) / 130) ** 2 - ((yy - 20) / 90) ** 2); q = random.Random(5)           # the picture: people standing on the Wall, floodlit, one night of November
    def pose(cx, cy, z, t):                                                    # a person: head, shoulders, legs
        for (ax, ay, rx, ry) in ((0, -52, 6.5, 8), (0, -30, 12, 17), (-5, -8, 5, 14), (5, -8, 5, 14)):
            G[((xx - cx - ax * z) / (rx * z)) ** 2 + ((yy - cy - ay * z) / (ry * z)) ** 2 < 1] = t
        if q.random() < .5:
            s_ = q.choice((-1, 1)); an = q.uniform(.2, 1.0)
            for u in np.linspace(0, 1, 14):
                G[((xx - cx - s_ * (9 + 24 * u * math.sin(an)) * z) / (3.6 * z)) ** 2 + ((yy - cy + (40 + 26 * u * math.cos(an)) * z) / (3.6 * z)) ** 2 < 1] = t
    for i in range(24):
        pose(8 + i * pw / 23 + q.uniform(-7, 7), 150, q.uniform(.92, 1.12), q.choice((.98, .9, .7, .45, .3)))
    G[150:250] = .30 + .10 * np.sin(xx[150:250] * .02); G[150:158] = .10; [G.__setitem__((slice(158, 250), slice(int(pw * i / 6), int(pw * i / 6) + 3)), .7) for i in range(1, 6)]
    for i in range(7):                                                         # paint on the concrete
        px, py = q.uniform(20, pw - 70), q.uniform(180, 225); P = [(px + t * 8, py + 14 * math.sin(t * 1.2 + i)) for t in range(8)]
        for cx, cy in P:
            G[(xx - cx) ** 2 + (yy - cy) ** 2 < 20] = q.choice((.75, .85)) if i % 2 else .04
    for i in range(30):                                                        # those below, seen from behind
        cx, z = i * pw / 28, q.uniform(1.5, 2.1); t = q.choice((.98, .92, .8)); G[((xx - cx) / (9 * z)) ** 2 + ((yy - 262 - q.uniform(-10, 14)) / (11 * z)) ** 2 < 1] = t; G[((xx - cx) / (20 * z)) ** 2 + ((yy - 306) / (22 * z)) ** 2 < 1] = t
    G += np.random.default_rng(3).normal(0, .05, G.shape); k.trame(np.clip(G, 0, 1), a, y_, 3.6, 45, .16); k.rect(a, y_, b, y_ + ph, e=2); D("الحشود فوق الجدار أمام بوابة براندنبورغ", (a + b) / 2, y_ + ph + 26, pw - 10, 15, gras=.62)
    for i in (0, 3):
        colonne(X[i], 368, cw, 358, 11.5)
    k.rect(x0, 744, x1, 747); D("انطلاق موسم جني الزيتون", x1 - w * .245, 798, w * .475, 40, gras=.8); [colonne(X[i], 826, cw, 258, 11.5) for i in (0, 1)]; k.rect(X[2] + 10, 764, X[2] + 12, 1084); D("ثلوج مرتقبة", X[2] - cw - 11, 800, cw * 1.6, 38, gras=.8); D("على المرتفعات التي تفوق 1200 متر", X[2] - cw - 11, 848, cw * 1.98, 19, gras=.64); [colonne(X[i], 866, cw, 216, 11.5) for i in (2, 3)]
    k.rect(x0, 1106, x1, H - 36, e=4); k.rect(x0 + 8, 1114, x1 - 8, H - 44, e=1.4); D("معصرة القرية", (x0 + x1) / 2, 1178, w * .6, 58, gras=.86, plume=50); D("مفتوحة ليلا ونهارا طيلة موسم الجني", (x0 + x1) / 2, 1250, w * .8, 28, gras=.68); D("أحضروا أكياسكم - العصر أمام أعينكم", (x0 + x1) / 2, 1304, w * .7, 24, gras=.64); D("لا نرد الثفل", (x0 + x1) / 2, 1354, w * .3, 21, gras=.64); [rameau(k, k, x0 + 40 if s_ > 0 else x1 - 40, 1200, 150, 1.2 if s_ > 0 else PI - 1.2, 6, .3 * s_, .26, 2.5, True, 4) for s_ in (1, -1)]
    x0, x1 = m + 44, n - 44; w = x1 - x0; X = [x1 - i * (cw + 22) for i in range(4)]; k.fr("16", x0, 66, 26, gras=.18, cote="gauche"); A("وفيات - إعلانات صغيرة", x1, 64, 28, .7, cote="droite"); A("صوت القمم - 15 نوفمبر 1989", x0 + 60, 62, 17, .6, cote="gauche"); k.rect(x0, 84, x1, 87); y = 106; l2 = 2 * cw + 22
    for t, q_ in (("وفاة", "تنعى العائلة ببالغ الحزن والأسى والدتها وجدتها نا تسعديت . تقام السهرة في بيت الفقيدة . يرجى ألا تترك في البيت مرآة مكشوفة ."), ("تعزية", "نساء القرية وقد تأثرن بهذا المصاب يقدمن للعائلة أخلص التعازي ويعدنها بالصمت ."), ("ضاع", "كلب حراسة بطوق من حديد . من وجده فليرجع الطوق على الأقل .")):
        y0 = y; k.rect(X[0] - l2, y, X[0], y + 10); A(t, X[0] - l2 / 2, y + 56, 42, .84, plume=50); f = colonne(X[0] - 14, y + 76, l2 - 28, 330, 20, q_); y = f + 2; k.rect(X[0] - l2, y0, X[0], y - 14, e=2.4)
    [colonne(X[i], y, cw, H - 40 - y, 11.5) for i in (0, 1)]; k.rect(X[2] + 10, 100, X[2] + 12, H - 40); y = 104
    for t in ("للبيع", "عروض عمل", "للإيجار", "متفرقات", "مواقيت الحافلات"):
        A(t, X[2], y + 28, 26, .8, cote="droite"); k.rect(x0, y + 44, X[2], y + 46); hh = r.randint(104, 140); [colonne(X[i], y + 52, cw, hh, 11.5) for i in (2, 3)]; y += hh + 72
    gc = 37; gx, gy = X[2] - 12 * gc, y + 40; A("كلمات متقاطعة", X[2], y + 26, 24, .8, cote="droite")                                   # crossword, half filled
    for j in range(int((H - 40 - gy) / gc)):
        for i in range(12):
            q_ = (gx + i * gc, gy + j * gc, gx + (i + 1) * gc, gy + (j + 1) * gc); (k.rect(*q_) if r.random() < .16 else k.rect(*q_, e=1.6))
    print("journal :", [z for z in e.controle() if len(z[0]) > 8 and "الحشود" not in z[0]][:8]); enc = np.zeros((n, n), np.float32); enc[n - H:] = np.asarray(k.im.resize((n, H), Image.LANCZOS), np.float32) / 255; u, v = grid(n); hors = 1 - smooth(v, 1 - H / n - .001, 1 - H / n); a, b, f = champ(n, 14222, 2.2, 2), champ(n, 14223, 1.8, 6), spectral(n, 14224, 1.0, 60, 700); dos = np.roll(enc[:, ::-1], 9, 0); pap = mix(rgb(176, 160, 122), rgb(150, 126, 84), a) * (1 + f * .018)[..., None]; c = pap * (1 - .10 * blur(dos, 1.5))[..., None]; c = mix(c, rgb(38, 35, 32), enc * (.80 + .15 * b))
    pli = np.exp(-np.abs(u - .5) / .0012) + np.exp(-np.abs(v - (1 - H / n / 2)) / .0012); c = mix(c, rgb(120, 98, 62), np.clip(pli, 0, 1) * .45); t = champ(n, 14225, 2.4, 2, 24) + (b - .5) * .06; an = smooth(t, .60, .72) * (1 - smooth(t, .72, .732)); c = mix(c, rgb(108, 74, 38), an * .55); c = mix(c, c * rgb(214, 190, 150), smooth(t, .72, .9) * .6); c = mix(c, rgb(150, 128, 88), hors)
    save("journal_1989", c, f * .00002 + (b - .5) * .0010 - np.clip(pli, 0, 1) * .0004, .82, size=.82, ao_k=.3)



# ------------------------------------------------------------------ school book: covers only, the drawings inside stay in textures_chambre.py
def c_cahier(w, h, dos=False):
    """Cover of the exercise book, one dark ink on blue paper; the back carries the multiplication tables, as on every notebook then. Returns the ink and the white label."""
    e = Etiquette(w, h, (0, 0, 0), 71, 3); k, et = e.encre((24, 34, 38)), e.encre((196, 182, 148))
    if not dos:
        k.rect(w * .07, h * .05, w * .93, h * .95, 18, 3); k.rect(w * .085, h * .065, w * .915, h * .935, 12, 1.2); frise(k, w * .12, w * .88, h * .86, 26, "losanges", 28); k.ar("كراس", w / 2, h * .245, 74, .86, plume=50, tire=.7); k.fr("CAHIER D'ÉCOLIER", w / 2, h * .325, 20, gras=.19)
        et.rect(w * .16, h * .385, w * .84, h * .66, 10); k.rect(w * .16, h * .385, w * .84, h * .66, 10, 2.4)
        for i, (a, b) in enumerate((("الاسم", "NOM"), ("القسم", "CLASSE"), ("المادة", "MATIÈRE"))):
            y = h * (.455 + i * .080); k.ar(a, w * .815, y, 17, .66, cote="droite"); k.fr(b, w * .185, y, 8.5, gras=.17, cote="gauche"); k.ligne([(w * (.19 + (.045, .075, .085)[i]) + 10, y + 1), (w * .715, y + 1)], 1.1)
        k.ar("96 صفحة", w * .74, h * .775, 23, .66); k.fr("96 PAGES", w * .27, h * .772, 13, gras=.18); X, Y = w / 2, h * .755; k.poly([(X - 30, Y - 10), (X, Y - 2), (X + 30, Y - 10), (X + 30, Y + 16), (X, Y + 24), (X - 30, Y + 16)]); k.blanc().ligne([(X, Y - 2), (X, Y + 24)], 2); [k.ligne([(X + s_ * 6, Y + 3 + i * 6 - 0), (X + s_ * 25, Y - 3 + i * 6)], 1.3) for s_ in (-1, 1) for i in range(3)]; k.plein()
    else:
        k.ar("جدول الضرب", w / 2, h * .095, 38, .78, mot=1.3); k.fr("TABLE DE MULTIPLICATION", w / 2, h * .135, 11.5, gras=.18)
        for i in range(12):
            X, Y = w * (.925 - (i % 3) * .29), h * (.16 + (i // 3) * .198); k.rect(X - w * .27, Y, X, Y + h * .188, 4, 1.4)
            for j in range(1, 11):
                k.fr("%d x %d = %d" % (i + 1, j, (i + 1) * j) if 0 else "%d X %d" % (i + 1, j), X - w * .155, Y + h * (.0155 * j + .012), 7.6, gras=.13, cote="droite"); k.ligne([(X - w * .135, Y + h * (.0155 * j + .012) - 5), (X - w * .110, Y + h * (.0155 * j + .012) - 5)], 1); k.ligne([(X - w * .135, Y + h * (.0155 * j + .012) - 2.4), (X - w * .110, Y + h * (.0155 * j + .012) - 2.4)], 1); k.fr(str((i + 1) * j), X - w * .035, Y + h * (.0155 * j + .012), 7.6, gras=.13, cote="droite")
        k.ar("صنع في الجزائر - ورق الصنوبر", w / 2, h * .975, 12, .62)
    return [np.asarray(q.im.resize((w, h), Image.LANCZOS), np.float32) / 255 for q in (k, et)]


# ------------------------------------------------------------------ front of the house
def timbre(e, x, y, w, h, encre, valeur, haut, bas, motif, blanc=(214, 210, 194)):
    """Perforated stamp, engraved in one colour."""
    b, k = e.encre(blanc), e.encre(encre); b.rect(x, y, x + w, y + h); b.blanc(); [b.rond(x + i * w / 11, Y, w / 34) for i in range(12) for Y in (y, y + h)]; [b.rond(X, y + i * h / 14, w / 34) for i in range(15) for X in (x, x + w)]; b.plein(); k.rect(x + w * .08, y + h * .07, x + w * .92, y + h * .93); k.blanc(); motif(k, x + w * .08, y + h * .07, w * .84, h * .86); k.fr(valeur, x + w * .86, y + h * .28, h * .14, gras=.2, cote="droite"); k.fr_dans(bas, x + w / 2, y + h * .895, w * .74, h * .062, gras=.17)
    if haut:
        k.ar_dans(haut, x + w * .5, y + h * .8, w * .74, h * .12, gras=.72)
    k.plein(); return k


def cachet(e, x, y, r, haut, date, bas, col=(38, 36, 40), ondes=0):
    k = e.encre(col, .80); k.rond(x, y, r, e=2.6); k.rond(x, y, r * .66, e=1.8); n = len(haut)
    for i, c in enumerate(haut):                                               # letters round the ring
        a = (i - (n - 1) / 2) * (2.1 / max(8, n)); import lettres as L_
        for q in L_.LETTRES[c][1]:
            z = r * .20; P = [(u * z - L_.LETTRES[c][0] * z / 2, v * z + r * .73) for u, v in q]; k.ligne([(x + p * math.cos(a) + q_ * math.sin(a), y + p * math.sin(a) - q_ * math.cos(a)) for p, q_ in P], r * .035)
    [k.fr(t, x, y + (i - .5) * r * .34 + r * .24, r * .21, gras=.17) for i, t in enumerate(date)]; k.poly(etoile(x, y + r * .83, r * .1, 5, .45))
    for i in range(ondes):
        k.ligne([(x + r + 6 + t * 5, y - r * .5 + i * r * .26 + 5 * math.sin(t * .42)) for t in range(int(r / 2.2))], 2.4)
    return k


def bord_avion(e, w, h, l=20, p=44):
    ro, bl = e.encre((166, 44, 40), .92), e.encre((40, 66, 124), .92)
    for i in range(-2, int(max(w, h) / p) * 2 + 4):
        a = (ro, bl)[i % 2]; X = i * p; a.poly([(X, 0), (X + 22, 0), (X + 10, l), (X - 12, l)]); a.poly([(X, h - l), (X + 22, h - l), (X + 10, h), (X - 12, h)]); [a.poly([(x_, X + 12), (x_ + l, X), (x_ + l, X + 22), (x_, X + 34)]) for x_ in (0, w - l)]
    return ro, bl


def m_marianne(k, x, y, w, h):                                                 # a sower's hand, sun behind: no known stamp
    soleil(k, x + w * .32, y + h * .62, w * .12, w * .34, 14, .5); k.rond(x + w * .32, y + h * .62, w * .09); [k.ligne([(x + w * .08, y + h * (.70 + i * .035)), (x + w * .5, y + h * (.66 + i * .035)), (x + w * .94, y + h * (.72 + i * .035))], 1.4) for i in range(3)]


def m_port(k, x, y, w, h):
    k.poly([(x + w * .1, y + h * .62), (x + w * .8, y + h * .62), (x + w * .68, y + h * .74), (x + w * .2, y + h * .74)]); k.rect(x + w * .28, y + h * .5, x + w * .56, y + h * .61); k.rect(x + w * .36, y + h * .34, x + w * .46, y + h * .5); [k.ligne([(x + w * .06, y + h * (.79 + i * .035)), (x + w * .94, y + h * (.79 + i * .035))], 1.4) for i in range(2)]


def f_numero(w, h):
    """Enamel plate, letters burnt in: soft edges, no paper grain."""
    e = Etiquette(w, h, (24, 48, 98), 81, 3, 0); b = e.encre((212, 210, 198)); b.rect(14, 14, w - 14, h - 14, 30, 11); b.fr("17", w / 2 + 6, h / 2 + 104, 208, gras=.21, esp=.30); b.rond(w / 2, 34, 0); return e.tirage(.15)


def f_boite(w, h):
    e = Etiquette(w, h, (206, 198, 174), 82, 3); k = e.encre((46, 48, 84), .9); griffonne(k, "Nna Tassadit", 30, 96, 25, 420, .13, graine=7); k.ar("نا تسعديت", w - 30, 170, 46, .52, plume=42, cote="droite", tremble=.05, pente=-.05); griffonne(k, "Ighil 17", 60, 178, 21, 300, .13, graine=9); return e.tirage(.8)


def f_plaque(w, h):
    e = Etiquette(w, h, (198, 194, 182), 83, 2, 0); k = e.encre((24, 24, 24)); k.rect(9, 9, w - 9, h - 9, 20, 7); [k.fr(t, x, h / 2 + 62, 124, gras=.17, esp=.16, etroit=.80) for t, x in (("03418", 262), ("178", 586), ("15", 768))]; return e.tirage(.3)


def f_avion(w, h):
    e = Etiquette(w, h, (204, 206, 200), 84, 2); ro, bl = bord_avion(e, w, h); bl.rect(44, 48, 282, 116, e=2.4); bl.fr("PAR AVION", 163, 92, 27, gras=.19); bl.ar("بالطائرة", 163, 150, 26, .66); timbre(e, w - 176, 44, 126, 160, (150, 62, 48), "3,60", None, "POSTES", m_marianne); cachet(e, w - 238, 152, 74, "MARSEILLE", ("24-10", "1989"), "", ondes=6)
    k = e.encre((38, 42, 92), .92, (0, 0)); griffonne(k, "Mme Vve Tassadit", 330, 304, 23, 520, .11, graine=3); griffonne(k, "Village d'Ighil", 372, 368, 22, 480, .11, graine=4); griffonne(k, "Tizi-Ouzou", 420, 430, 22, 480, .11, graine=5); griffonne(k, "Algérie", 470, 490, 23, 400, .11, graine=6); k.ligne([(468, 506), (616, 500)], 3); return e.tirage(.7)


def f_avion_dos(w, h):
    e = Etiquette(w, h, (204, 206, 200), 85, 3); p = e.encre((172, 174, 166)); p.ligne([(24, 22), (w / 2, h * .55), (w - 24, 22)], 5); q = e.encre((220, 222, 214)); q.ligne([(26, 28), (w / 2, h * .565), (w - 26, 28)], 3); k = e.encre((38, 42, 92), .92); griffonne(k, "Exp. 13 rue des Dominicaines, Marseille", 40, 236, 13.5, 380, .12, 2.5, graine=12); return e.tirage(.7)


def f_facture(w, h):
    e = Etiquette(w, h, (204, 200, 184), 86, 2); ro, bl, no = e.encre((172, 58, 38)), e.encre((38, 62, 110)), e.encre((44, 42, 44), .82, (2, -1)); ro.rect(0, 0, w, 92); ro.blanc(); ro.ar("كهروغاز", w - 30, 62, 46, .84, plume=50, cote="droite"); ro.fr("KAHROGAZ", 104, 48, 24, gras=.21, cote="gauche"); ro.fr("ÉLECTRICITÉ ET GAZ", 104, 74, 11, gras=.18, cote="gauche"); ro.poly([(52, 16), (32, 52), (50, 52), (40, 80), (76, 40), (56, 40), (68, 16)]); ro.plein()
    bl.ar("فاتورة الكهرباء", w - 30, 142, 30, .74, cote="droite"); bl.fr("FACTURE D'ÉLECTRICITÉ", 30, 138, 14, gras=.18, cote="gauche"); bl.rect(28, 164, w - 28, 286, 6, 2); bl.ligne([(w / 2, 164), (w / 2, 286)], 1.6)
    for i, (a, b) in enumerate((("المشترك", "ABONNÉ"), ("العنوان", "ADRESSE"), ("رقم العداد", "COMPTEUR"))):
        Y = 194 + i * 36; bl.ar(a, w - 40, Y, 17, .64, cote="droite"); bl.fr(b, 40, Y, 9, gras=.17, cote="gauche"); i < 2 and bl.ligne([(28, Y + 14), (w - 28, Y + 14)], 1)
    for t, X, Y in (("VVE TASSADIT", 122, 194), ("IGHIL 17", 130, 230), ("024173", 146, 266)):                               # dot-matrix printer: everything in capitals, a little off its line
        no.fr(t, X, Y + 1, 13, gras=.12, cote="gauche", esp=.3)
    y0, C_ = 306, (w - 28, w - 210, w - 330, w - 440, 28); bl.rect(28, y0, w - 28, y0 + 40); bl.blanc(); [bl.ar_dans(t, (C_[i] + C_[i + 1]) / 2, y0 + 27, abs(C_[i] - C_[i + 1]) - 12, 16, gras=.68) for i, t in enumerate(("البيان", "الكمية", "السعر", "المبلغ دج"))]; bl.plein(); [bl.ligne([(X, y0), (X, y0 + 262)], 1.6) for X in C_]
    for i, (a, q_, p_, m_) in enumerate((("استهلاك الكهرباء", "118 KWH", "0,34", "40,12"), ("الاشتراك", "2", "6,50", "13,00"), ("كراء العداد", "2", "1,75", "3,50"), ("رسوم", "", "", "7,92"), ("متأخرات", "3", "", "187,40"), ("المجموع", "", "", "251,94"))):
        Y = y0 + 68 + i * 37; bl.ligne([(28, Y + 10), (w - 28, Y + 10)], 1); bl.ar_dans(a, w - 38, Y, 160, 17, gras=.62, cote="droite"); [no.fr(t, X, Y, 12, gras=.12, cote="droite", esp=.3) for t, X in ((q_, w - 222), (p_, w - 344), (m_, w - 456)) if t]
    ro.rect(28, 592, w - 28, 690, 8, 5); ro.ar("آخر إنذار", w - 180, 650, 44, .86, plume=50); ro.fr("DERNIER RAPPEL", 170, 652, 23, gras=.2); bl.ar_dans("يقطع التيار يوم 30 نوفمبر 1989 إذا لم يتم التسديد", w / 2, 732, w - 70, 22, gras=.66); bl.fr("COUPURE LE 30 NOVEMBRE 1989", w / 2, 768, 14, gras=.18); [bl.rect(28 + i * 11, 792, 34 + i * 11, 795) for i in range(51)]
    bl.ar("قسيمة الدفع", w - 30, 830, 20, .7, cote="droite"); bl.fr("TALON À RETOURNER", 30, 826, 10, gras=.17, cote="gauche"); no.fr("024173 0004 025194", 30, 868, 15, gras=.12, cote="gauche", esp=.34); cachet(e, w - 120, 826, 58, "IGHIL", ("02 NOV", "1989"), "", (96, 58, 118)); return e.tirage(.7)


def f_avis(w, h):
    e = Etiquette(w, h, (202, 180, 122), 87, 2, 1.5); no, ro = e.encre((36, 32, 30), .92), e.encre((150, 38, 28), .92); no.rect(22, 22, w - 22, h - 22, e=4); no.ar("بلدية إغيل", w - 46, 74, 28, .7, cote="droite"); no.fr("COMMUNE D'IGHIL", 46, 70, 13, gras=.18, cote="gauche"); no.rect(46, 92, w - 46, 94); no.ar("إعلان", w / 2, 198, 84, .94, plume=50, tire=.7); no.fr("AVIS À LA POPULATION", w / 2, 282, 22, gras=.2)
    no.ar_dans("يقطع الماء يومين من كل ثلاثة أيام", w / 2, 344, w - 110, 36, gras=.76); no.ar_dans("احتفظوا بالماء في بيوتكم", w / 2, 408, w - 220, 32, gras=.7); no.fr("EAU COUPÉE DEUX JOURS SUR TROIS", w / 2, 448, 15, gras=.18); no.fr("FAITES DES RÉSERVES", w / 2, 476, 15, gras=.18); ro.rect(46, 502, w - 46, 508); ro.ar_dans("لا تخرجوا الماشية ليلا", w / 2, 582, w - 120, 52, gras=.9, plume=50); ro.fr("NE SORTEZ PAS LE BÉTAIL LA NUIT", w / 2, 652, 19, gras=.2); ro.rect(46, 672, w - 46, 678)
    no.ar("نوفمبر 1989", w - 60, 742, 25, .66, cote="droite"); no.ar("رئيس البلدية", w - 60, 792, 25, .7, cote="droite"); k = e.encre((36, 40, 96), .9, (0, 0)); k.ligne(arabe.lisse([(w - 230 + u, 830 - v) for u, v in ((0, 0), (22, 46), (34, 60), (30, 20), (28, -14), (52, 12), (70, 22), (74, 4), (92, 16), (104, 2), (124, 12), (150, 26), (120, 40), (40, 6), (-6, -18), (70, -12), (190, 4))], 8), 3, True); cachet(e, 150, 788, 74, "COMMUNE", ("IGHIL",), "", (98, 58, 122)); return e.tirage(1.0)


def f_carte(w, h):
    """Colour postcard of the seventies: the Old Port by late sun, three screened inks slightly out of register."""
    e = Etiquette(w, h, (224, 216, 194), 88, 3, 1.4); ja, ro, bl, no = e.encre((226, 178, 76), .8), e.encre((190, 74, 60), .7), e.encre((40, 92, 138), .8), e.encre((36, 32, 44), .8); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); hz = 286; bl.trame(np.where(yy < hz, .78 - .62 * yy / hz, .55 + .3 * (yy - hz) / (h - hz)), 0, 0, 4, 15); ja.trame(np.where(yy < hz, .1 + .7 * (yy / hz) ** 2, .25 * np.exp(-((xx - w * .62) / 90) ** 2)), 0, 0, 4, 0); ro.trame(np.where(yy < hz, .35 * (yy / hz) ** 3, .02), 0, 0, 4, 75)
    q = montagnes(w, 150, 21, 2, .7, .25); [a.poly([(0, hz)] + [(i, hz - 118 + q[0][i] * 90) for i in range(w)] + [(w, hz)]) for a in (ro,)]; bl.trame(np.where((yy > hz - 118 + q[0][None] * 90) & (yy < hz), .5, 0), 0, 0, 4, 15); X, Y = w * .60, hz - 78                       # the hill and its basilica
    for a, f in ((no, 1),):
        a.rect(X - 26, Y - 30, X + 30, Y); a.rect(X - 40, Y - 66, X - 24, Y); a.rect(X - 36, Y - 86, X - 28, Y - 66); a.poly(cercle(X + 10, Y - 30, 13, 16, PI, 2 * PI)); a.ligne([(X - 32, Y - 86), (X - 32, Y - 98)], 3)
    r = random.Random(8); x = -8
    while x < w:                                                               # house fronts on the quay
        l, z = r.randint(34, 58), r.randint(58, 96); t = r.choice((0, 0, 1, 2)); [a.blanc().rect(x, hz - z, x + l, hz + 2) for a in (bl, ro, no)]; [a.plein() for a in (bl, ro, no)]; ja.rect(x, hz - z, x + l, hz + 2) if t else 0; t == 2 and ro.trame(np.full((z, l), .3, np.float32), max(0, x), hz - z, 4, 75); ro.poly([(x - 2, hz - z), (x + l + 2, hz - z), (x + l - 4, hz - z - 8), (x + 4, hz - z - 8)])
        for i in range(int(l / 13)):
            for j in range(int(z / 19)):
                no.rect(x + 6 + i * 13, hz - z + 8 + j * 19, x + 11 + i * 13, hz - z + 18 + j * 19)
        no.rect(x + l, hz - z, x + l + 1.4, hz); x += l + 1
    no.rect(0, hz, w, hz + 5)
    for i in range(8):                                                         # fishing boats
        X, Y, z = 30 + i * 84 + r.uniform(-16, 16), hz + 34 + (i % 3) * 32, .8 + (i % 3) * .32; [a.blanc().poly([(X - 34 * z, Y - 8 * z), (X + 40 * z, Y - 11 * z), (X + 28 * z, Y + 8 * z), (X - 26 * z, Y + 8 * z)]) for a in (bl, ja)]; [a.plein() for a in (bl, ja)]; (ro, bl, no)[i % 3].poly([(X - 32 * z, Y - 1 * z), (X + 37 * z, Y - 3 * z), (X + 28 * z, Y + 8 * z), (X - 26 * z, Y + 8 * z)]); no.ligne([(X, Y - 8 * z), (X, Y - 74 * z)], 2.2); no.ligne([(X, Y - 70 * z), (X + 34 * z, Y - 14 * z)], 1); no.trame(np.full((12, int(56 * z)), .45, np.float32), max(0, X - 26 * z), min(h - 13, Y + 9 * z), 3.4, 45)
    b = e.encre((236, 228, 206), .97); b.fr("SOUVENIR DE MARSEILLE", w / 2, 40, 23, gras=.2); b.fr("LE VIEUX PORT", w / 2, 66, 12, gras=.17); return e.tirage(.6)


def f_carte_dos(w, h):
    e = Etiquette(w, h, (210, 204, 184), 89, 3); g = e.encre((96, 104, 110)); g.rect(w / 2 + 28, 30, w / 2 + 30, h - 34); [g.rect(w / 2 + 52, 250 + i * 44, w - 30, 251.4 + i * 44) for i in range(4)]; g.fr("ÉDITIONS DU PORT", w / 2 + 18, h - 14, 7, gras=.15); timbre(e, w - 118, 22, 92, 116, (44, 92, 104), "2,20", None, "POSTES", m_port); cachet(e, w - 168, 106, 52, "MARSEILLE", ("02-09", "1989"), "", ondes=5); k = e.encre((38, 42, 92), .92, (0, 0))
    griffonne(k, "Ici tout va bien. Le travail est dur mais je pense à la maison. Ferme bien la porte le soir et ne réponds à personne. Je rentre pour les olives.", 22, 56, 11, 300, .12, 2.9, graine=31); [griffonne(k, t, w / 2 + 56, 246 + i * 44, 13, 270, .12, graine=40 + i) for i, t in enumerate(("Mme Vve Tassadit", "Village d'Ighil", "Tizi-Ouzou", "Algérie"))]; return e.tirage(.7)


@mat(1.0, "nouvelle matière : plaques et papiers de la façade (planche)", 2048, True)
def papiers_facade():
    """Number of the house, label of the letter box, number plate, letters nobody took in. Names and firms are invented."""
    n = 2048; from textures_facade import PAPIERS_F as P; c = np.full((n, n, 3), (176 / 255, 160 / 255, 128 / 255), np.float32)
    for k, f in dict(numero=f_numero, boite=f_boite, plaque=f_plaque, avion=f_avion, avion_dos=f_avion_dos, facture=f_facture, avis=f_avis, carte=f_carte, carte_dos=f_carte_dos).items():
        coller(c, P[k], f(*P[k][2:]))
    verso(c, P["facture"], P["facture_dos"], (200, 195, 178))
    a, b, f = champ(n, 15711, 2.0, 5), champ(n, 15712, 1.7, 14), spectral(n, 15713, .9, 80); c = c * (1 + f * .02)[..., None]; c = mix(c, rgb(150, 130, 92), .08 + smooth(a, .5, .95) * .25); c = mix(c, rgb(66, 58, 42), smooth(b, .76, .93) * .32); au = np.exp(-((champ(n, 15714, 2.4, 3) - .60) / .010) ** 2); c = mix(c, rgb(122, 96, 60), au * .45); u, v = grid(n); X, Y = u * n, v * n; email = np.zeros((n, n), np.float32)
    for k in ("numero", "plaque"):                                             # enamel and pressed tin: chips, rust
        x, y, w, h = P[k]; m = ((X > x) & (X < x + w) & (Y > y) & (Y < y + h)).astype(np.float32); b_ = np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y)); ch = m * smooth(champ(n, 15715, 1.9, 14, 200) + np.exp(-np.clip(b_, 0, 999) / 16) * .22, .80, .82); c = mix(c, mix(rgb(70, 42, 28), rgb(120, 70, 38), b), ch); co = m * smooth(champ(n, 15716, 1.6, 20, None, (1, .05)), .74, .92); c = mix(c, rgb(120, 78, 46), co * .4); email = np.maximum(email, m * (1 - ch))
    save("papiers_facade", c, f * .00002 + (a - .5) * .0004 * (1 - email) + email * .0002, .64 + a * .15 - email * .42, size=1.0, ao_k=.2)



# ------------------------------------------------------------------ bedroom
def ch_cadran(w, h):
    """Dial of the alarm clock: two inks and a luminous paint gone green."""
    e = Etiquette(w, h, (206, 195, 164), 101, 3, .6); k, ro, lu = e.encre((30, 27, 24)), e.encre((160, 44, 32)), e.encre((150, 164, 112), .9); X, Y = w / 2, h / 2; k.rond(X, Y, 288, e=2.2); k.rond(X, Y, 264, e=1.6); k.rond(X, Y, 116, e=1.2)
    for i in range(60):
        a = i * PI / 30; b = i % 5 == 0; k.ligne([(X + r_ * math.sin(a), Y - r_ * math.cos(a)) for r_ in (264, 288)], 6 if b else 2)
    for i in range(1, 13):
        a = i * PI / 6; x, y = X + 208 * math.sin(a), Y - 208 * math.cos(a); k.fr(str(i), x, y + 32, 64, gras=.17, esp=.20, etroit=.9); lu.rond(X + 298 * math.sin(a), Y - 298 * math.cos(a), 6.5)
    for i in range(24):                                                        # small dial of the alarm
        a = i * PI / 12; ro.ligne([(X + r_ * math.sin(a), Y + 78 - r_ * math.cos(a)) for r_ in (32, 38 if i % 6 else 43)], 1.6)
    k.ar("الفجر", X, Y - 58, 42, .78, plume=50); k.fr("EL FEDJR", X, Y - 26, 13, gras=.18); k.fr("2 RUBIS", X, Y + 146, 9.5, gras=.16); return e.tirage(.5)


def ch_serenol(w, h):
    e = Etiquette(w, h, (214, 208, 192), 102, 3); bl, ro = e.encre((30, 84, 112)), e.encre((176, 44, 38)); bl.rect(0, 0, 122, h); bl.rect(122, h - 44, w, h); bl.blanc(); bl.rond(61, 74, 34, e=6); bl.ligne([(30, 74), (92, 74)], 6); [bl.rond(61, 146 + i * 42, 15 - i * 2) for i in range(4)]; bl.plein(); bl.ar_dans("سيرينول", w - 28, 96, 236, 62, gras=.88, plume=50, cote="droite"); bl.fr_dans("SÉRÉNOL", 252, 94, 204, 34, gras=.2); ro.rect(150, 130, w - 30, 134); bl.ar("أقراص مهدئة", w - 30, 180, 28, .66, cote="droite"); bl.fr("CALMANT", 150, 176, 17, gras=.18, cote="gauche"); bl.ar("30 قرصا", w - 30, 230, 26, .66, cote="droite"); bl.fr("30 COMPRIMÉS SÉCABLES", 150, 224, 14, gras=.17, cote="gauche"); bl.blanc().fr("TABLEAU A - RESPECTER LES DOSES PRESCRITES", 376, h - 16, 10.5, gras=.18); bl.plein(); return e.tirage(.7)


def ch_coraline(w, h):
    e = Etiquette(w, h, (212, 198, 166), 103, 3); ro, br = e.encre((158, 42, 34)), e.encre((74, 48, 38)); ro.rect(0, 0, w, 40); ro.rect(0, h - 40, w, h); ro.rect(0, 46, w, 49); ro.rect(0, h - 49, w, h - 46); X, Y = 96, 150; ro.poly([(X, Y + 50)] + [(X + 48 * math.sin(t) ** 3 * 1.05, Y - (39 * math.cos(t) - 15 * math.cos(2 * t) - 6 * math.cos(3 * t) - 3 * math.cos(4 * t))) for t in np.linspace(PI, 3 * PI, 50)]); ro.blanc().ligne([(X - 46, Y), (X - 14, Y), (X - 6, Y - 22), (X + 6, Y + 24), (X + 14, Y), (X + 46, Y)], 4); ro.plein()
    ro.ar_dans("كورالين", w - 30, 140, 226, 64, gras=.88, plume=50, cote="droite"); ro.fr_dans("CORALINE", 266, 138, 186, 30, gras=.21); br.ar_dans("نقط للقلب", w - 30, 204, 170, 28, gras=.7, cote="droite"); br.fr("GOUTTES POUR LE COEUR", 176, 200, 13.5, gras=.17, cote="gauche"); br.fr("FLACON DE 20 ML", 176, 230, 11, gras=.16, cote="gauche"); return e.tirage(.8)


def ch_jasmin(w, h):
    """Perfume label: gold on night green."""
    e = Etiquette(w, h, (190, 156, 84), 104, 3, .6); ve, bl = e.encre((22, 40, 34)), e.encre((214, 206, 180)); ve.rect(0, 0, w, h); ve.blanc(); ve.rect(14, 14, w - 14, h - 14, e=4); ve.rect(22, 22, w - 22, h - 22, e=1.4); P = [(48, 408), (48, 170)] + cercle(w / 2, 170, w / 2 - 48, 24, PI, 2 * PI, 118) + [(w - 48, 408)]; ve.ligne(P + [P[0]], 2.4); ve.ar("ياسمين", w / 2, 288, 60, .84, plume=50); ve.ar("الليل", w / 2, 350, 34, .76, plume=50); ve.fr("JASMIN DE NUIT", w / 2, 392, 13, gras=.18); ve.fr("EXTRAIT", w / 2, 436, 12, gras=.18, esp=.6); r = random.Random(2)
    for x, y, z in ((w / 2, 126, 1.0), (w / 2 - 62, 172, .7), (w / 2 + 62, 172, .7)):
        for i in range(5):
            a = i * 2 * PI / 5 - PI / 2 + r.uniform(-.1, .1); q = [(x + z * (8 * math.cos(a) + 40 * t * math.cos(a) - 15 * math.sin(PI * t) * s_ * math.sin(a)), y + z * (8 * math.sin(a) + 40 * t * math.sin(a) + 15 * math.sin(PI * t) * s_ * math.cos(a))) for s_, T in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for t in T]; bl.poly(q)
        ve.plein().rond(x, y, 6 * z); ve.blanc().rond(x, y, 3.4 * z); [ve.poly(feuille(x + s_ * 30 * z, y + 24 * z, 40 * z, PI / 2 - s_ * .9, .16)) for s_ in (-1, 1)]
    return e.tirage(.5)


def ch_fleur(w, h):
    e = Etiquette(w, h, (210, 196, 160), 105, 3); ve, oc, bl = e.encre((42, 88, 62)), e.encre((190, 104, 34)), e.encre((226, 220, 200)); ve.rect(12, 12, w - 12, h - 12, 22, 6); ve.rect(22, 22, w - 22, h - 22, 16, 1.6); ve.rect(22, 300, w - 22, 348); oc.ar_dans("ماء الزهر", w / 2 + 66, 140, 326, 78, gras=.88, plume=50, mot=1.1); ve.fr("EAU DE FLEUR", w / 2 + 60, 214, 25, gras=.2); ve.fr("D'ORANGER", w / 2 + 60, 252, 25, gras=.2); ve.blanc().ar("مقطر في البيت", w / 2, 334, 27, .7); ve.plein(); ve.fr("DISTILLÉE À LA MAISON", w / 2, 374, 12, gras=.17); X, Y = 88, 190
    ve.ligne([(X - 26, Y + 92), (X - 8, Y + 30), (X + 4, Y - 60), (X + 22, Y - 118)], 5, True); [ve.poly(feuille(X + a, Y + b, l, t, .20)) for a, b, l, t in ((-6, 22, 74, .5), (-14, 48, 60, 2.7), (4, -56, 62, 2.5), (10, -80, 58, -.3), (22, -112, 44, -1.5))]
    for x, y, z in ((X + 2, Y - 12, 1.0), (X - 22, Y + 72, .7)):
        for i in range(5):
            a = i * 2 * PI / 5 + .3; bl.poly(feuille(x, y, 40 * z, a, .24)); ve.ligne(feuille(x, y, 40 * z, a, .24), 1.3)
        oc.rond(x, y, 9 * z)
    oc.rond(X + 44, Y - 58, 23); return e.tirage(.8)


def ch_avion(w, h):
    e = Etiquette(w, h, (200, 198, 184), 106, 2); bord_avion(e, w, h); bl = e.encre((44, 70, 122)); bl.poly([(50, 78), (122, 60), (108, 44), (120, 42), (148, 56), (190, 47), (204, 53), (150, 72), (118, 98), (106, 96), (122, 74), (56, 88)]); bl.fr("PAR AVION", 128, 136, 22, gras=.19); timbre(e, w - 172, 42, 118, 152, (96, 62, 88), "1,40", None, "POSTES", m_port); cachet(e, w - 232, 146, 70, "MARSEILLE", ("17-03", "1974"), "", ondes=6); k = e.encre((44, 42, 78), .86, (0, 0))
    [griffonne(k, t, x, y, z, 520, .11, graine=60 + i) for i, (t, x, y, z) in enumerate((("Mme Tassadit", 300, 330, 25), ("Village d'Ighil", 344, 396, 23), ("Grande-Kabylie", 382, 460, 23), ("Algérie", 450, 526, 24)))]; return e.tirage(.9)


def ch_avion_dos(w, h):
    e = Etiquette(w, h, (200, 198, 184), 107, 2); bord_avion(e, w, h); p = e.encre((158, 156, 142)); p.ligne([(20, 20), (w / 2, h * .56), (w - 20, 20)], 5); q = e.encre((218, 216, 202)); q.ligne([(24, 26), (w / 2, h * .57), (w - 24, 26)], 3); k = e.encre((44, 42, 78), .86); griffonne(k, "Exp. 13 rue des Dominicaines, Marseille", 210, 460, 18, 560, .12, 2.6, graine=71); return e.tirage(.9)


def ch_henne(w, h):
    e = Etiquette(w, h, (182, 160, 108), 108, 3, 1.4); ve, ro = e.encre((58, 84, 42)), e.encre((132, 56, 28)); ve.rect(0, 0, w, 76); ve.rect(0, h - 76, w, h); ve.blanc(); frise(ve, 0, w, 18, 40, "losanges", 52); frise(ve, 0, w, h - 58, 40, "losanges", 52); ve.plein(); ve.ar("حناء", w / 2, 176, 78, .88, plume=50, tire=.5); ve.fr("HENNÉ", w / 2, 232, 26, gras=.21); X, Y = w / 2, 448
    for i, (dx, l, a, r0) in enumerate(((-58, 128, -.20, 17), (-22, 158, -.05, 18), (16, 152, .06, 18), (52, 124, .20, 16))):          # open hand, with its patterns left in paper
        P = [(X + dx + l * t * math.sin(a), Y - 26 - l * t * math.cos(a)) for t in np.linspace(0, 1, 8)]; ro.ligne(P, r0 * 2, True)
    ro.poly([(X - 78, Y - 40), (X + 70, Y - 40), (X + 74, Y + 40), (X + 44, Y + 96), (X - 48, Y + 96), (X - 78, Y + 40)]); ro.ligne([(X + 58, Y + 50), (X + 92, Y + 6), (X + 122, Y - 44)], 34, True); ro.blanc(); ro.rond(X - 2, Y + 14, 36, e=4); ro.poly(etoile(X - 2, Y + 14, 25, 8, .5)); [ro.rond(X - 2 + 46 * math.cos(q * PI / 6), Y + 14 + 46 * math.sin(q * PI / 6), 3.4) for q in range(12)]; [ro.rect(X - 50, Y + 70 + q * 9, X + 46, Y + 74 + q * 9) for q in range(3)]
    for i, (dx, l, a, r0) in enumerate(((-58, 128, -.20, 17), (-22, 158, -.05, 18), (16, 152, .06, 18), (52, 124, .20, 16))):
        for t in (.42, .62, .86):
            x, y = X + dx + l * t * math.sin(a), Y - 26 - l * t * math.cos(a); ro.poly([(x - 9, y), (x, y - 11), (x + 9, y), (x, y + 11)]) if t < .8 else ro.ligne(cercle(x, y, 9, 14, PI, 2 * PI), 3)
    ro.plein(); ro.ar("أوراق مسحوقة", w / 2, 598, 27, .7); ve.ar("100 غ", w - 70, 604, 22, .7); ve.fr("100 G", 66, 604, 15, gras=.19); return e.tirage(1.0)


def ch_ordonnance(w, h):
    e = Etiquette(w, h, (212, 207, 190), 109, 3); bl = e.encre((40, 58, 104)); bl.poly([(24, 34), (38, 34), (38, 20), (52, 20), (52, 34), (66, 34), (66, 48), (52, 48), (52, 62), (38, 62), (38, 48), (24, 48)]); bl.ar("مستوصف القرية", w - 20, 44, 24, .72, cote="droite"); bl.fr("DISPENSAIRE D'IGHIL", w - 20, 70, 9.5, gras=.18, cote="droite"); bl.rect(18, 84, w - 18, 86); bl.ar("وصفة طبية", w / 2, 116, 19, .7); bl.ar("الاسم :", w - 20, 150, 13, .62, cote="droite"); bl.ligne([(90, 154), (w - 66, 154)], 1); bl.fr("LE", 22, 178, 7.5, gras=.17, cote="gauche"); k = e.encre((38, 40, 80), .9, (0, 0)); griffonne(k, "Nna Tassadit", 110, 150, 9.5, 240, .12, graine=80); griffonne(k, "12/11/89", 42, 178, 8.5, 160, .12, graine=81)
    [griffonne(k, t, 34, 224 + i * 38, 10.5, 330, .12, 2.4, graine=82 + i) for i, t in enumerate(("Sérénol : 1 le soir.", "Coraline : 20 gouttes.", "Ne plus dormir seule.", "Ne plus veiller la nuit."))]; k.ligne(arabe.lisse([(220 + u, 420 - v) for u, v in ((0, 0), (16, 34), (24, 20), (22, -8), (44, 10), (58, 16), (62, 2), (80, 10), (106, 18), (60, 26), (-4, -6), (130, 0))], 8), 2.2, True); cachet(e, 268, 428, 44, "SANTE", ("IGHIL",), "", (90, 62, 122)); return e.tirage(.7)


@mat(1.0, "nouvelle matière : papiers, étiquettes et cadran (planche)", 2048, True)
def papiers_chambre():
    """Sheet of small printed things: dial of the alarm clock, medicine boxes, labels, airmail envelopes, henna packet, prescription. Every brand is invented."""
    n = 2048; from textures_chambre import PAPIERS as P; c = np.full((n, n, 3), (176 / 255, 156 / 255, 118 / 255), np.float32)
    for k, f in dict(cadran=ch_cadran, serenol=ch_serenol, coraline=ch_coraline, jasmin=ch_jasmin, fleur=ch_fleur, avion=ch_avion, avion_dos=ch_avion_dos, henne=ch_henne, ordonnance=ch_ordonnance).items():
        coller(c, P[k], f(*P[k][2:]))
    verso(c, P["ordonnance"], P["ordonnance_dos"], (208, 202, 184))
    for k, col in (("kraft", (150, 118, 76)), ("or", (150, 116, 52))):
        x, y, w, h = P[k]; c[y:y + h, x:x + w] = np.array(col) / 255
    a, b, f = champ(n, 13302, 2.0, 5), champ(n, 13303, 1.7, 14), spectral(n, 13304, .9, 80); c = c * (1 + f * .02)[..., None]; c = mix(c, rgb(150, 118, 70), .12 + smooth(a, .5, .95) * .25); c = mix(c, rgb(84, 62, 38), smooth(b, .74, .92) * .30); save("papiers_chambre", c, f * .00002, .62 + a * .15, size=1.0, ao_k=.1)



# ------------------------------------------------------------------ prints laid on the object itself
POCHOIRS = {"semoule": (0, 0, 1024, 640), "butane": (0, 640, 704, 384)}        # in the 1024 sheet, y down


@mat(.30, "nouvelle matière : encres et peintures au pochoir, découpées par l'alpha (sac de semoule, bouteille de gaz)", 1024, True)
def pochoirs():
    """What is printed or sprayed straight on a thing: ink caught by the threads of a sack, white paint chipped off a gas bottle. Cut out by the alpha."""
    n = 1024; C = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32); u, v = grid(n); x, y, w, h = POCHOIRS["semoule"]; e = Etiquette(w, h, (0, 0, 0), 121, 2, 2.2); ro, bl = e.encre((128, 36, 24)), e.encre((40, 54, 84))
    ro.ar("سميد ممتاز", w / 2, 186, 146, .90, plume=50, mot=1.2); bl.fr("SEMOULE SUPÉRIEURE", w / 2, 334, 54, gras=.2); bl.fr("DE BLÉ DUR", w / 2, 408, 38, gras=.2); epi(ro, 150, 560, 78, -PI / 2 - .3, 8); epi(ro, 178, 560, 78, -PI / 2 + .3, 8); ro.ar("25 كلغ", w / 2 + 20, 556, 92, .80); ro.fr("ES-SOUNBOULA", w - 158, 546, 20, gras=.2); ro.rect(60, 604, w - 60, 614); ro.rect(60, 14, w - 60, 24); print(e.controle())
    t = [np.asarray(q.im.resize((w, h), Image.LANCZOS), np.float32) / 255 for q in e.encres]; k = 2 * PI * 92; tr = (.5 + .5 * np.sin(u[:h] * k)) * (.5 + .5 * np.sin(v[:h] * k)); a, f = champ(n, 14801, 1.9, 6)[:h], spectral(n, 14802, .9, 90)[:h]; m = np.maximum(*t); C[y:y + h, x:x + w] = np.where((t[1] > t[0])[..., None], rgb(40, 54, 84), rgb(128, 36, 24)); al[y:y + h] = m * smooth(tr * .55 + a * .45 + f * .10, .26, .44)
    x, y, w, h = POCHOIRS["butane"]; e = Etiquette(w, h, (0, 0, 0), 122, 2, 0); b = e.encre((0, 0, 0)); b.ar("بوتان", w / 2, 160, 132, .86); b.fr("BUTANE", w / 2, 300, 58, gras=.21); b.fr("13 KG", w / 2, 362, 34, gras=.2); b.blanc(); [b.rect(0, Y, w, Y + 5) for Y in (269,)]; b.plein(); print(e.controle())      # bridge of the stencil
    m = np.asarray(b.im.resize((w, h), Image.LANCZOS), np.float32) / 255; a, f, sc = champ(n, 14803, 1.9, 9)[:h, :w], spectral(n, 14804, 1.1, 60)[:h, :w], scratches(n, 14805, thr=1.7)[:h, :w]; flou = blur(m, 5) * .30 * smooth(champ(n, 14806, 1.2, 60)[:h, :w], .5, .9); C[y:y + h, x:x + w] = mix(rgb(196, 192, 176), rgb(150, 132, 104), smooth(a, .35, .75) * .8); al[y:y + h, x:x + w] = np.maximum(m * (1 - smooth(a + f * .10, .60, .68)) * (1 - np.clip(sc * 1.4, 0, 1)), flou)
    al = np.clip(al, 0, 1); save("pochoirs", C, al * .00005, .80, size=.30, ao_k=0, alpha=al)


if __name__ == "__main__":
    if sys.argv[1:2] == ["voir"]:                                                # one print alone
        f = globals()[sys.argv[2]]; w, h = (int(q) for q in sys.argv[4].split("x")); Image.fromarray((f(w, h) * 255).astype(np.uint8)).save(sys.argv[3]); sys.exit()
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
