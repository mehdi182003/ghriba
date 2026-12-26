"""Every material of the house: names in the .glb files + textures -> what Unreal needs. Runs with a normal Python (numpy, Pillow).

- reads the material names, their scale (metres per UV unit) and their rooms in game/assets/models/<room>/*.glb;
- sorts each one into a kind (opaque, tissu, voile...) with its textures and settings -> build/unreal/matieres.json, read by matieres.py;
- converts the .webp files of the rooms asked for into build/unreal/tex/: .png with alpha, .jpg without (Unreal keeps the JPEG as source: assets four times smaller);
- makes four small detail textures, for close looks with the torch.

usage: python unreal/scripts/prepare_matieres.py [couloir salon ...]      (default: every room). Only what changed is redone.
"""
import glob, hashlib, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prepare_couloir import MODELS, OUT, ROOT, TEX, read_glb

W = lambda s: set(s.split())
# made by build_couloir.py: left alone when they exist
COULOIR = W("carreaux enduit peinture platre_nu chaux bois_vieux bois_verni metal_peint granito pierre laine mur_c ampoule photo1 photo2 photo3 main_henne flaque nuit vide")
IGNORE = W("oeil peau peau_main peau_tete robe")                                    # the creature: build_teryel.py
AUSSI = dict(noir="noir_use", fil="coton_file", miroir="miroir_pique", verre="vitre_sale", ampoule="ampoule_poudree", ampoule_morte="ampoule_poudree", dorure="dorure_usee", meche="meche_brulee")
TISSU = W("amendil coton coton_file fil cordon couverture_laine crepe_noir drap fouta_rayee jute laine_ballot laine_burnous laine_filee laine_rouge linceul robe_fete soie_burnous tapis tapis_brun tapis_salon tissage_axxam toile_matelas toile_rouge toison_brute velours velours_damas velours_uni vichy_rouge robe_noyee couverture_berrak tunique_berrak tablier_rose tablier_bleu voile_mariee voile_noye")      # voile_*: soaked, it moulds what is under it and hides it; dithered, it was a mosquito net
VOILAGE = W("drap_lave robe_fleurie toile_bain verre_martele")                      # thin and opaque: a light behind shows through, and shadows on it
CIRE = W("cire_use smen raquette citron oignon pousse_verte resine_rose calcite corail peau_noyee peau_berrak")
FEUILLAGE = W("feuilles_olivier feuilles_figue plantes_sauvages lierre arbres_loin feuilles_vigne herbes_seches oliviers_loin capillaire laurier_rose cresson dentelle feuilles_chene_vert feuilles_frene feuilles_lentisque feuilles_zeen feuilles_houx fougere_aigle feuilles_sol")
VOILE = W("coulures_facade boue_rive griffures empreintes_boue empreintes_moulin mains_roche mains_glace pochoirs pochoir_source comptes_moulin pas_mouilles pochoir_ecole")
ROCHE = W("roche_taillee roche_caverne sol_caverne")
FILET = W("filet_source")                                                           # falling water
COULE = W("jus_olive huile_neuve")                                                  # opaque liquids that run down where they are steep
EAU = W("eau_noire eau_flaque eau_mare eau_source eau_repandue")
MECHE = W("cheveux_noyes cheveux_noyes_brins cheveux_trempes")                     # wet hair, strands along V: the highlight follows them
DEUX_FACES = W("linceul tissage_axxam jute amendil robe_fete drap vichy_rouge fouta_rayee robe_noyee couverture_berrak tablier_rose tablier_bleu voile_mariee voile_noye")
TRAME = W("toile_araignee cheveux_meches cheveux_trempes toison_poil toison_meche")      # soft alpha: dithered, TSR smooths it
PLANCHES = W("lettre_recto lettre_verso boites_fer tirage_date galette glace_armoire toile_ciree amendil tapis_salon coffre_sculpte porte_sculptee ikufan_releves fer_cle tableau_efface tableau_complet ardoises_ecole dessus_pupitre carte_algerie") # drawings and writing: BC7
ROMPU = W("")                                                                     # marks that show when they come back (email_blanc on the refrigerator): M_Rompu is written but was never compiled, try it on a wall of samples first
BUEE = W("buee_cuisine buee_miroir buee_vitre")                                    # mist on a glass or a mirror: a decal would not hold on glass
VEINE = r"^(bois_|noyer|cedre|teck|coffre_sculpte|porte_sculptee|poteau_bois)"
RAYURE = r"^(alu|argent|acier|laiton|chrome|cuivre|fer_|fonte|tole|zinc|metal|email|faience|porcelaine|formica|plastique|bakelite|noir|caoutchouc|dorure|ampoule|tube_neon|gres_turc|marbre|tuyau|verre)"
PAPIER = r"^(papiers_|portrait_|calendrier|journal|cahier|lettre|carton|tirage|sac_papier|cuir|os_)"
MAILLE = dict(grain=.22, fibre=.09, veine=.28, rayure=.30)                          # metres covered by one repeat of the detail
FORCE = dict(grain=.30, fibre=.30, veine=.22, rayure=.10)
VERRES = dict(verre=((.86, .90, .87), 1.0), verre_vitre=((.84, .90, .87), .8), verre_the=((.84, .93, .87), .12), verre_vert=((.20, .42, .24), .25), verre_lampe=((.95, .93, .88), .35))
REGLAGES = {
                                                                        # what the eye asked for
    "velours_damas": dict(Duvet=.9), "velours_uni": dict(Duvet=.9), "soie_burnous": dict(Duvet=.25), "tapis_salon": dict(Duvet=.6),
    "eau_source": dict(Absorption=(.060, .045, .050), Rides=.03, Gouttes=.12), "eau_noire": dict(Absorption=(.35, .30, .32), Rides=.05, Gouttes=.16), "eau_mare": dict(Gouttes=.07, Houle=.002, Absorption=(.30, .30, .36), Diffusion=(.0016, .0013, .0008)), "eau_flaque": dict(Absorption=(.050, .060, .085), Diffusion=(.0012, .0010, .0007)),
    "eau_repandue": dict(FlotteAlpha=1.0, Film=1.0, Rides=2.0, Gouttes=0.0, Houle=0.0),
    "voile_noye": dict(Duvet=0.0, Teinte=(.20, .21, .215), Rugosite=.72), "voile_mariee": dict(Duvet=0.0, Teinte=(.80, .78, .74), Rugosite=.85),      # soaked: no fluff, grey and shining
    "jus_olive": dict(Defilement=.55), "huile_neuve": dict(Defilement=.16),         # repeats per second along the fall
    "braise_vive": dict(Lueur=6.0, Palpitation=1.0), "arbres_loin": dict(Transmission=.5), "dentelle": dict(Transmission=.5), "drap_lave": dict(Transmission=.45), "toile_bain": dict(Transmission=.35), "verre_martele": dict(Transmission=.8),
}


def usages():
    """-> {material: {"lieux": {room: [pieces]}, "m_par_uv": metres, "etendue": UV span}}, one cached line per .glb."""
    p = os.path.join(OUT, "matieres_glb.json"); old = json.load(open(p)) if os.path.exists(p) else {}
    new, out = {}, {}
    for f in sorted(glob.glob(os.path.join(MODELS, "*", "*.glb"))):
        k = os.path.relpath(f, MODELS).replace("\\", "/"); s = os.stat(f); st = [s.st_size, int(s.st_mtime)]
        if old.get(k, {}).get("st") != st:
            r = {}
            for m, pos, _, uv, t in read_glb(f):
                a, b, c = pos[t[:, 0]], pos[t[:, 1]], pos[t[:, 2]]; d, e, g = uv[t[:, 0]], uv[t[:, 1]], uv[t[:, 2]]
                area = np.linalg.norm(np.cross(b - a, c - a), axis=1); du, dv = e - d, g - d; au = np.abs(du[:, 0] * dv[:, 1] - du[:, 1] * dv[:, 0]); ok = (au > 1e-9) & (area > 1e-9)
                if ok.any():
                    q = np.sqrt(area[ok] / au[ok]); o = np.argsort(q); w = np.cumsum(area[ok][o]); r.setdefault(m, []).append([float(q[o][np.searchsorted(w, w[-1] / 2)]), float(w[-1]), float((uv.max(0) - uv.min(0)).max())])
                else:
                    r.setdefault(m, []).append([0, 0, 0])
            old[k] = dict(st=st, m={m: [max(v, key=lambda x: x[1])[0], sum(x[1] for x in v), max(x[2] for x in v)] for m, v in r.items()})
        new[k] = old[k]
        for m, (q, w, e) in new[k]["m"].items():
            o = out.setdefault(m, dict(lieux={}, q=[], etendue=0)); o["lieux"].setdefault(k.split("/")[0], []).append(k.split("/")[1][:-4]); o["q"].append((w, q)); o["etendue"] = max(o["etendue"], e)
    json.dump(new, open(p, "w"))
    for o in out.values():
        o["m_par_uv"] = round(max(o.pop("q"))[1], 4)                                 # scale on the piece where it covers the most
    return out


def fiches():
    """Scale written in the notes: {material: metres, or 0 when laid once}."""
    r = {}
    for d in ("OBJETS.md", "OBJETS_COULOIR.md"):
        for l in open(os.path.join(ROOT, "docs", d), encoding="utf-8"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if l.startswith("| `") and len(c) in (3, 4) and re.search(r"(^|\s)[\d,]+ m$|posée une fois", c[-1]):
                r[c[0].strip("`")] = 0 if "une fois" in c[-1] else float(c[-1].split()[-2].replace(",", "."))
    return r


def matiere(n, u, sets, alpha, taille):
    """One material: kind, master, textures, settings."""
    s = AUSSI.get(n, n); t = sets.get(s, {}); d = dict(genre="opaque", maitre="M_Objet", textures={}, scalaires={}, vecteurs={}, interrupteurs={}, deux_faces=n in DEUX_FACES)
    if n in COULOIR:
        return dict(d, genre="couloir", maitre="")
    q = u.get("m_par_uv") or 1.0; S, V = d["scalaires"], d["vecteurs"]
    if n in VERRES:
        d.update(genre="verre", maitre="M_Verre", textures=dict(ORM="vitre_sale_orm", Albedo="vitre_sale_albedo")); V["Transmittance"], S["Salete"] = VERRES[n]
    elif n == "the":
        d.update(genre="uni", maitre="M_Uni"); V["Couleur"] = (.030, .011, .004); S.update(Rugosite=.05)
    elif n == "ecran":
        d.update(genre="lumineux", maitre="M_Ecran")
    elif not t:
        return dict(d, genre="manquante", maitre="")
    elif set(t) == {"albedo"}:
        d.update(genre="ciel", maitre="M_Ciel", textures=dict(Albedo=t["albedo"])); S["Intensite"] = 10.0 if n == "lune" else 1.76          # albedo / 3, brought back to our fixed exposure (2 ^ 2.4)
        d["melange"] = "opaque" if not alpha else "decoupe" if n == "lune" else "translucide"
    else:
        d["textures"] = {k: t[v] for k, v in (("Albedo", "albedo"), ("Normal", "normal"), ("ORM", "orm")) if v in t}
        g = "buee" if n in BUEE else "meche" if n in MECHE else "voile" if n in VOILE else "filet" if n in FILET else "coule" if n in COULE else "eau" if n in EAU else "feuillage" if n in FEUILLAGE and alpha else "voilage" if n in VOILAGE else "roche" if n in ROCHE else "cire" if n in CIRE else "tissu" if n in TISSU else "lumineux" if n in ("braise_vive", "tube_neon", "ampoule_poudree") else ("decoupe" if alpha < .35 or n in TRAME else "voile") if alpha else "opaque"
        d["genre"] = g; d["maitre"] = dict(opaque="M_Objet", meche="M_Meche", buee="M_Buee", tissu="M_Tissu", cire="M_Cire", decoupe="M_Decoupe", feuillage="M_Feuillage", voilage="M_Feuillage", voile="M_Voile", eau="M_Eau", filet="M_Filet", coule="M_Liquide", roche="M_Roche", lumineux="M_Lumineux")[g]
        if g == "voilage":
            d.update(melange="opaque", deux_faces=True)
        if g == "meche":
            d["melange"] = "decoupe" if alpha else "opaque"; S["Trame"] = 1.0 if alpha else 0.0
        if g == "eau" and alpha:
            S["FlotteAlpha"] = 1.0
        if n == "eau_repandue":
            d["melange"] = "decoupe"                                                 # a film with an edge: everything outside the alpha is cut away
        if g in ("decoupe", "feuillage") and n in TRAME:
            S["Trame"] = 1.0
        f = "fibre" if n in TISSU | VOILAGE or re.match(PAPIER, n) else "veine" if re.match(VEINE, n) else "rayure" if re.match(RAYURE, n) else "grain"
        if g == "roche":
            S["Taille"] = q * 100
        elif g not in ("voile", "eau", "meche", "buee", "filet", "coule", "decoupe", "feuillage"):
            d["textures"]["Detail"] = "detail_" + f; S.update(DetailEchelle=round(q / MAILLE[f], 3), Detail=0 if n in ("miroir", "glace_armoire", "miroir_pique") else FORCE[f] * (.5 if re.match(PAPIER, n) else 1))
        if g == "opaque" and taille >= 2048 and q >= 1 and u.get("etendue", 0) > 1.3:
            d["interrupteurs"]["Macro"] = True                                       # large tiled surfaces: slow variation hides the repeats
            d["maitre"] = "M_Grand"                                                  # same body, virtual textures: only the tiles on screen are in memory
    if n in ROMPU and d["maitre"] == "M_Objet":
        d["maitre"] = "M_Rompu"
    for k, v in REGLAGES.get(n, {}).items():
        (V if isinstance(v, tuple) else S)[k] = v
    return d


def details():
    """RG = relief (DirectX), B = colour, A = roughness. 512 px, seamless. Then three flat textures: defaults of the virtual texture master."""
    for k, c in (("albedo", (128, 124, 118)), ("normal", (128, 128, 255)), ("orm", (255, 200, 0))):
        Image.new("RGB", (512, 512), c).save(os.path.join(OUT, "tex", "defaut_vt_%s.png" % k))
    n = 512; o = os.path.join(OUT, "tex"); rng = np.random.default_rng(7); fx, fy = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)
    def bruit(lo, hi, ax=1.0, ay=1.0, p=1.0):
        r = np.hypot(fx * ax, fy * ay); s = np.fft.fft2(rng.standard_normal((n, n))) * np.where((r > lo) & (r < hi), 1 / np.maximum(r, 1) ** p, 0); x = np.real(np.fft.ifft2(s)); return x / x.std()
    def traits(k, lmin, lmax, sens=None, larg=.8):
        h = np.zeros((n, n)); y, x = np.mgrid[-larg * 3:larg * 3 + 1, 0:1]
        for _ in range(k):
            a = rng.uniform(0, 2 * np.pi) if sens is None else sens + rng.normal(0, .06); l = rng.uniform(lmin, lmax); c = rng.uniform(-1, 1) * .02; t = np.arange(0, l, .5); a = a + c * t; px, py = rng.uniform(0, n) + np.cumsum(np.cos(a)) * .5, rng.uniform(0, n) + np.cumsum(np.sin(a)) * .5; w = np.sin(np.pi * t / l) * rng.uniform(.4, 1)
            np.maximum.at(h, (py.astype(int) % n, px.astype(int) % n), w)
        f = np.exp(-(fx ** 2 + fy ** 2) * (larg / n * 2 * np.pi) ** 2 / 2); return np.real(np.fft.ifft2(np.fft.fft2(h) * f))
    def ecrire(nom, h, k, col, rug):
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; z = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); c = lambda x: np.clip(.5 + .16 * (x - x.mean()) / x.std(), 0, 1)
        a = np.stack([-gx * z * .5 + .5, -gy * z * .5 + .5, c(col), c(rug)], 2); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(os.path.join(o, nom + ".png"), compress_level=3)
    if all(os.path.exists(os.path.join(o, "detail_%s.png" % f)) for f in MAILLE):
        return
    a = bruit(8, 200, p=1.1); b = np.maximum(bruit(20, 120, p=.6) - 1.1, 0); ecrire("detail_grain", a * .5 - b * 1.2, .55, a - b * 2, bruit(6, 90, p=1) + b)
    a = traits(5200, 14, 60, larg=.9); ecrire("detail_fibre", a / a.std(), .42, a, bruit(4, 60, p=1) - a / a.std() * .5)
    a = bruit(6, 220, 1, 9, .7); b = traits(900, 10, 46, np.pi / 2, .8); b = b / b.std(); ecrire("detail_veine", a * .35 - b * .5, .5, a - b, a * .6 + b)
    a = traits(420, 30, 260, larg=.6); a = a / a.std(); b = bruit(2, 20, p=1.4); ecrire("detail_rayure", -a * .5, .30, bruit(3, 40, p=1.2), a * 1.1 + b * .9)


# muslin read as solid cloth: its embroidery is drawn by the alpha, so what shows through (dark, wet) is baked in the colour. Linear colour of what is under
DESSOUS = dict(voile_noye_albedo=(.022, .020, .018), voile_mariee_albedo=(.022, .020, .018))


def fondre(i, dessous):
    a = np.asarray(i).astype(np.float32) / 255; c = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4)
    c = c * a[..., 3:] + np.array(dessous, np.float32) * (1 - a[..., 3:]); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
    return Image.fromarray((c * 255 + .5).clip(0, 255).astype(np.uint8))


def convertir(n, vus):
    """-> [file, sha1]. PNG with alpha, else JPEG 4:4:4."""
    s = os.path.join(TEX, n + ".webp"); h = hashlib.sha1(open(s, "rb").read() + (repr(DESSOUS[n]).encode() if n in DESSOUS else b"")).hexdigest()
    if vus.get(n, ["", ""])[1] == h and os.path.exists(os.path.join(OUT, "tex", vus[n][0])):
        return n, vus[n]
    with Image.open(s) as i:
        i = fondre(i, DESSOUS[n]) if n in DESSOUS else i; f = n + (".png" if i.mode == "RGBA" else ".jpg")
        i.save(os.path.join(OUT, "tex", f), **(dict(compress_level=3) if i.mode == "RGBA" else dict(quality=95 if n.endswith("normal") else 92, subsampling=0)))
    return n, [f, h]


def main(lieux):
    os.makedirs(os.path.join(OUT, "tex"), exist_ok=True); details()
    use, doc = usages(), fiches(); p = os.path.join(OUT, "matieres.json"); old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    sets, dims = {}, {}
    for f in glob.glob(os.path.join(TEX, "*.webp")):
        b = os.path.basename(f)[:-5]; m = re.fullmatch(r"(.+)_(albedo|normal|orm)", b)
        if m:
            sets.setdefault(m[1], {})[m[2]] = b
            with Image.open(f) as i:
                x = None
                if i.mode == "RGBA":
                    c = old.get("textures", {}).get(b, {}); a = c.get("alpha")
                    if a is None:
                        x = np.asarray(i.getchannel("A")); a = float(((x > 8) & (x < 247)).mean() / max((x > 8).mean(), 1e-6))
                    x = round(max(a, .01), 3)
                dims[b] = dict(taille=list(i.size), alpha=x)
    noms = sorted(set(use) | {n for n in sets if n not in IGNORE and not n.startswith("teryel_")}); M = {}
    for n in noms:
        s = sets.get(AUSSI.get(n, n), {}); a = dims.get(s.get("albedo"), {}); d = matiere(n, use.get(n, {}), sets, a.get("alpha") or 0, max(a.get("taille", [0]))); u = use.get(n, {})
        d.update(lieux=sorted(u.get("lieux", {})), m_par_uv=u.get("m_par_uv"), etendue_uv=round(u.get("etendue", 0), 2))
        d.update(nanite=d["genre"] in ("opaque", "tissu", "cire", "roche", "couloir", "voilage", "coule", "lumineux"), ombre=d["genre"] not in ("voile", "buee", "ciel", "verre", "eau", "filet"))        # advice for whoever places the pieces
        M[n] = d
    T = {}
    for n, d in M.items():
        for k, t in d["textures"].items():
            if t.startswith("detail_"):
                T[t] = dict(fichier=t + ".png", sorte="detail"); continue
            T[t] = dict(dims[t], sorte="ciel" if n == "ciel_nuit" else "planche" if k == "Albedo" and (dims[t]["alpha"] or n in PLANCHES or re.match(r"^(portrait_|papiers_|calendrier|journal|cahier)", n)) else k.lower())
            T[t].update(seuil=d["genre"] in ("decoupe", "feuillage", "meche"), vt=d["maitre"] == "M_Grand")
    want = {t for n, d in M.items() if not lieux or set(d["lieux"]) & set(lieux) for t in d["textures"].values() if not t.startswith("detail_")}
    vus = {k: [v["fichier"], v["sha1"]] for k, v in old.get("textures", {}).items() if v.get("sha1")}
    with ThreadPoolExecutor(3) as ex:
        vus.update(ex.map(lambda t: convertir(t, vus), sorted(want)))
    for t, d in T.items():
        if t in vus:
            d["fichier"], d["sha1"] = vus[t]
        elif t.startswith("detail_"):
            d["sha1"] = hashlib.sha1(open(os.path.join(OUT, "tex", t + ".png"), "rb").read()).hexdigest()
    for k in ("albedo", "normal", "orm"):
        T["defaut_vt_" + k] = dict(fichier="defaut_vt_%s.png" % k, sha1="1", sorte=k, taille=[512, 512], vt=True)
    G = {}
    for n, d in M.items():
        G.setdefault(d["genre"], []).append(n)
    ech = ["%s : %.2f m dans les fichiers, %.2f m dans la fiche" % (n, M[n]["m_par_uv"], v) for n, v in doc.items() if v and M.get(n, {}).get("m_par_uv") and not .6 < M[n]["m_par_uv"] / v < 1.6]
    bilan = dict(genres={g: len(v) for g, v in sorted(G.items())}, sans_texture=G.get("manquante", []), sans_piece=[n for n in noms if n not in use], echelles=ech)
    json.dump(dict(matieres=M, textures=T, bilan=bilan), open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(M), "matieres", bilan["genres"]); print("sans texture :", *bilan["sans_texture"]); print("sans piece :", *bilan["sans_piece"]); print("echelles :", *ech, sep="\n  ")
    print(len(want), "textures pretes,", sum(os.path.getsize(os.path.join(OUT, "tex", vus[t][0])) for t in want) >> 20, "Mo")


if __name__ == "__main__":
    main(sys.argv[1:])
