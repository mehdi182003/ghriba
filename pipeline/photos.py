"""Family portraits: veiled women in the white haik, rendered then aged into prints."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from noise import spectral, norm01, smooth, mix, rgb
from PIL import Image


def person(x, y, s=1.0, turn=0.0, seed=0):
    P = prof([(.30, 0), (.27, .45), (.24, .9), (.255, 1.18), (.225, 1.36), (.135, 1.50), (.118, 1.60), (.118, 1.70), (.085, 1.79), (.0, 1.83)], 10)
    zs = [q[1] for q in P]; rs = [q[0] for q in P]
    gx, gz = .06, 1.17                               # where her hand closes the cloth
    def f(u, v):
        a = u * math.tau + math.pi
        z = 1.83 * (1 - (1 - v) ** 1.0)
        r = float(np.interp(z, zs, rs))
        dx = math.sin(a) * .25
        front = max(0, math.cos(a))
        phi, d = math.atan2(z - gz, dx - gx), math.hypot(dx - gx, z - gz)
        n = noise.noise(Vector((dx * 3 + seed, z * 2, math.cos(a))))
        fold = math.sin(phi * 13 + n * 3.5) * min(.028, .006 + d * .035) * (.35 + .65 * front)
        fold += math.sin(a * 11 + n * 5) * .022 * max(0, 1 - z / 1.0) * (1 - .4 * front)
        fold *= min(1, (1.83 - z) / .35)
        pinch = .05 * math.exp(-(d / .09) ** 2) * front
        r = r + fold + pinch
        return (math.sin(a) * r, -math.cos(a) * r * (.80 if z < 1.35 else .80 + .35 * min(1, (z - 1.35) / .2)), z)
    c = sheet(f, 260, 200, "sel", "haik")
    bm = bmesh.new(); bm.from_mesh(c.data)           # the slit she looks through
    k = [q for q in bm.faces if (lambda m: m.y < 0 and ((m.x - .012) / .040) ** 2 + ((m.z - 1.645) / .030) ** 2 < 1)(q.calc_center_median())]
    bmesh.ops.delete(bm, geom=k, context="FACES"); bm.to_mesh(c.data); bm.free()
    m = c.modifiers.new("t", "SOLIDIFY"); m.thickness = .006; apply(c)
    head = lathe(prof([(0, 1.5), (.08, 1.55), (.092, 1.66), (.06, 1.76), (0, 1.78)], 5), "noir", 24)
    eye = lathe(prof([(0, -.012), (.012, 0), (0, .012)], 4), "email", 12, (.014, -.093, 1.648))
    return place(join([c, head, eye], "p"), (x, y, 0), (0, 0, turn), s)


def shoot(name, people, w, h, cam, lens, seed):
    reset()
    s = bpy.context.scene
    for p in people:
        person(*p)
    place(box((9, .1, 5), mat="plastique_gris", bev=0), (0, 1.5, 2.4)); place(box((9, 9, .1), mat="plastique_gris", bev=0), (0, 0, -.05))
    for loc, e, r in (((-1.8, -3.0, 2.9), 330, .35), ((2.5, -3.5, 1.5), 40, .8)):
        l = bpy.data.lights.new("l", "POINT"); l.energy, l.shadow_soft_size = e, r
        o = bpy.data.objects.new("l", l); o.location = loc; s.collection.objects.link(o)
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c
    c.location, c.data.lens, c.rotation_euler = cam, lens, (math.radians(90), 0, 0)
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 24, True
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.filepath = tmp = os.path.join(ROOT, "build", name + ".png")
    bpy.ops.render.render(write_still=True)
    g = np.asarray(Image.open(tmp).convert("L").resize((w, h))).astype(np.float32) / 255
    n = 1024
    f = lambda a: a[:h, :w]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx / w - .5) * 1.1, yy / h - .5)
    g = np.clip((g - .06) * 1.15, 0, 1) ** .85 + f(spectral(n, seed, .5, 90)) * .022
    if name != "photo2":                              # someone scratched the faces out
        for (px, py) in ([(.5, .325)] if name == "photo1" else [(.258, .352)]):
            for k in range(26):
                a, q = np.random.default_rng(k + seed).random(2)
                a = a * 3.14
                d = np.abs((xx - (px + (q - .5) * .10) * w) * math.sin(a) - (yy - (py + (q - .5) * .05) * h) * math.cos(a))
                along = np.hypot(xx - px * w, yy - py * h) / w
                g = np.where((d < .9) & (along < .10 + .05 * q), .80 + .1 * q, g)
    c3 = mix(rgb(34, 24, 16), rgb(196, 176, 138), np.clip(g, 0, 1)) * (1 - .55 * smooth(r, .34, .72))[..., None]
    st = f(norm01(spectral(n, seed + 1, 2.4, 1)))
    c3 = mix(c3, rgb(112, 80, 44), smooth(st, .55, .95) * .35)
    c3 = mix(c3, rgb(176, 156, 118), smooth(f(norm01(spectral(n, seed + 2, 1.5, 6))) - .35 * smooth(.5 - r, 0, .3), .90, .97) * .8)
    b = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) < 22
    c3[b] = c3[b] * .25 + rgb(188, 170, 134) * .75
    Image.fromarray((np.clip(c3, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, name + ".webp"), quality=90)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    k = sys.argv[1]
    if k == "1": shoot("photo1", [(0, 0, 1, 0, 1)], 600, 800, (0, -2.6, 1.25), 38, 31)
    if k == "2": shoot("photo2", [(-.42, 0, 1, .15, 2), (.42, .1, .93, -.15, 3)], 640, 800, (0, -3.4, 1.15), 36, 32)
    if k == "3": shoot("photo3", [(-.55, 0, 1, .1, 4), (.35, .15, 1.0, -.1, 5), (.95, -.1, .62, -.3, 6)], 640, 840, (.15, -4.2, 1.1), 40, 33)
