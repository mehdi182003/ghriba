"""media/objets/<object>.png for every prop that has no picture yet, read back from the delivered files (nothing is exported again).

usage: images_objets.py <place script, e.g. moulin olives source tala> [--part=0/2] [--res=1000x750] [--spp=20]        one process per picture, so memory stays low
       images_objets.py <place script> --un=<object>                                                                  that one only
"""
import importlib, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atelier

if __name__ == "__main__":
    opt = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--")); modules = [a for a in sys.argv[1:] if not a.startswith("--")]; res = opt.get("res", "1000x750"); spp = opt.get("spp", "20")
    [importlib.import_module("objets_" + m) for m in modules]
    if "un" in opt:
        atelier.revoir(opt["un"], tuple(int(x) for x in res.split("x")), int(spp), {}); sys.exit()
    a, b = (int(x) for x in opt.get("part", "0/1").split("/")); sortie = os.environ.get("SORTIE", atelier.IMG); reste = [n for n, q in atelier.ATELIER.items() if q["f"].__module__ in ["objets_" + m for m in modules]]
    for n in reste[a::b]:
        if not any(os.path.exists(os.path.join(d, n + ".png")) for d in (sortie, atelier.IMG)):
            r = subprocess.run([sys.executable, __file__, *modules, "--un=" + n, "--res=" + res, "--spp=" + spp], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); print(n, "ok" if r.returncode == 0 else r.stderr[-300:], flush=True)
