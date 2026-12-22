"""Denoises the nine bakes and packs them: one EXR per room, one light group per channel + average tint."""
import json, os
import numpy as np, OpenEXR, pyoidn
T = {}
for r in ("couloir", "salon", "axxam"):
    ch = []
    for g in range(3):
        a = np.ascontiguousarray(np.load(f"build/lm_{r}_{g}.npy").astype(np.float32))
        if a.max() > 0:
            a = pyoidn.denoise(a, filter_type="RTLightmap")
        m = a.reshape(-1, 3).mean(0)
        T[f"{r}_{g}"] = [round(float(x), 4) for x in (m / max(m.mean(), 1e-9))]
        ch.append(a.mean(-1).clip(0).astype(np.float16))
    with OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": np.stack(ch, -1)}) as f:
        f.write(f"game/assets/lightmaps/{r}.exr")
    print(r, os.path.getsize(f"game/assets/lightmaps/{r}.exr") // 1024, "KB")
json.dump(T, open("game/assets/lightmaps/teintes.json", "w"), indent=1)
