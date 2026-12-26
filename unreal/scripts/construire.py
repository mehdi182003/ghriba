"""The game as a program anyone can run, without Unreal: python unreal/scripts/construire.py [icone] [essai|final] [zip]

icone : the painted G of the title -> unreal/Ghriba/Build/Windows/Application.ico
essai : cooks and packs into build/exe/essai, with the console and a log, to check it
final : same files, without console nor log -> build/exe/final
zip   : build/exe/Ghriba_v<VERSION>_Windows.zip, with LISEZMOI.txt, ready for a GitHub release (less than 2 GB per file)
The editor must be closed: this laptop has not enough memory for both.
"""
import os, shutil, subprocess, sys, time, zipfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
VERSION = "0.1"
UAT = r"C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\RunUAT.bat"
EDITOR = r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"          # said outright: with a plugin that is not on by default, UAT looks for an editor built for this very project
PROJECT, OUT = os.path.join(ROOT, "unreal", "Ghriba", "Ghriba.uproject"), os.path.join(ROOT, "build", "exe")
LISEZMOI = """GHRIBA, version %s
Jeu d'horreur à la première personne, inspiré des contes kabyles.

LANCER
  Décompresser tout le dossier, puis double-cliquer sur Ghriba.exe.
  Windows peut afficher « Windows a protégé votre ordinateur », parce que le jeu n'est pas signé :
  Informations complémentaires, puis Exécuter quand même.
  Le premier lancement est plus long : le jeu prépare ses images pour la carte graphique.
  Après quelques secondes, il mesure l'ordinateur et choisit lui-même la qualité de l'image.

IL FAUT
  Windows 10 ou 11 en 64 bits, 8 Go de mémoire, %s Go de disque, une carte graphique DirectX 11 ou 12.
  Vieil ordinateur, peu de mémoire vidéo, ou le jeu ne démarre pas : lancer plutôt « Ghriba (ancien PC).cmd ».
  Il utilise DirectX 11 : moins de 1 Go de mémoire vidéo au lieu de 2 à 2,5.

TOUCHES
  Z Q S D ou W A S D  marcher          Maj  courir          C ou Ctrl  s'accroupir
  Souris  regarder    E  agir, prendre, se cacher           Tab  ce qu'on porte
  F  lampe torche     Espace  retenir son souffle, caché
  G  qualité de l'image (Mini, Bas, Moyen, Haut, Max)       B  la choisir d'après l'ordinateur
  H  images par seconde                Échap  pause, puis quitter
  À l'écran titre, V  visiter tous les lieux, sans monstre ni énigme

C'est une première version : certains sons, textes et lieux ne sont pas définitifs.
"""


def icone():
    from PIL import Image
    t = Image.open(os.path.join(ROOT, "build", "unreal", "titre.png")).convert("RGBA"); w, h = t.size; a = t.getchannel("A").crop((0, 0, int(w * .2075), int(h * .62))).point(lambda v: 255 if v > 40 else 0); b = a.getbbox(); g = t.crop(b)
    s = 256; o = Image.new("RGBA", (s, s), (13, 10, 9, 255)); k = 196 / max(g.size); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS); o.alpha_composite(g, ((s - g.width) // 2, (s - g.height) // 2))
    p = os.path.join(ROOT, "unreal", "Ghriba", "Build", "Windows"); os.makedirs(p, exist_ok=True); o.save(os.path.join(p, "Application.ico"), sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)]); o.save(os.path.join(ROOT, "build", "unreal", "icone.png")); print("icone", b)


def construire(kind):
    """The second kind of the day reuses what the first one cooked."""
    dest = os.path.join(OUT, kind); cooked = os.path.join(ROOT, "unreal", "Ghriba", "Saved", "Cooked", "Windows"); config = dict(essai="Development", final="Shipping")[kind]; again = "-skipcook" if "-skipcook" in sys.argv and os.path.isdir(cooked) else "-cook"
    if os.path.isdir(dest):                                                     # only ever holds what this script made
        shutil.rmtree(dest)
    t = time.time(); r = subprocess.call([UAT, "BuildCookRun", "-project=" + PROJECT, "-noP4", "-platform=Win64", "-clientconfig=" + config, "-build", again, "-stage", "-pak", "-iostore", "-compressed", "-prereqs", "-archive", "-archivedirectory=" + dest, "-utf8output", "-unattended", "-nocompileeditor", "-unrealexe=" + EDITOR, "-nodebuginfo"])
    print("construit" if r == 0 else "ECHEC %d" % r, kind, round((time.time() - t) / 60, 1), "min"); return r


def zipper():
    src = os.path.join(OUT, "final", "Windows"); size = sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(src) for f in F) / 1e9; open(os.path.join(src, "LISEZMOI.txt"), "w", encoding="utf-8-sig", newline="\r\n").write(LISEZMOI % (VERSION, str(round(size + .5, 1)).replace(".", ",")))
    open(os.path.join(src, "Ghriba (ancien PC).cmd"), "w", encoding="ascii", newline="\r\n").write('@start "" "%~dp0Ghriba.exe" -dx11\n')
    p = os.path.join(OUT, "Ghriba_v%s_Windows.zip" % VERSION)
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
        for d, _, F in os.walk(src):
            for f in F:
                q = os.path.join(d, f)
                if not f.startswith("Manifest_") and not f.endswith(".pdb"):
                    z.write(q, os.path.join("Ghriba", os.path.relpath(q, src)), zipfile.ZIP_STORED if f.endswith((".ucas", ".pak")) else None)
    print("%s : %.2f Go (%.2f Go une fois ouvert)" % (p, os.path.getsize(p) / 1e9, size)); print("TROP GROS pour GitHub" if os.path.getsize(p) >= 2 ** 31 else "tient sur GitHub")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "icone":
            icone()
        elif a in ("essai", "final"):
            if construire(a):
                sys.exit(1)
        elif a == "zip":
            zipper()
