"""Static light rig shared by Blender (bake, previews) and Godot (via lights.json).

energy uses Godot units with inverse-square falloff; Cycles power = 4*pi^2*energy.
group: channel of the light map (0 = R, 1 = G, 2 = B).
"""
import math
LIGHTS = [
    dict(name="ampoule", room="couloir", group=0, type="point", pos=(0, 2.6, 2.34), color=(1.0, .74, .42), energy=1.5, radius=.03, range=9),
    dict(name="lune_couloir", room="couloir", group=1, type="spot", pos=(5.4, 5.35, 5.0), target=(.95, 6.62, 1.62), color=(.50, .66, 1.0), energy=95, radius=.10, angle=15, range=16),
    dict(name="tele", room="salon", group=2, type="spot", pos=(-1.80, 6.50, .82), target=(-4, 6.1, .75), color=(.60, .78, 1.0), energy=2.4, radius=.18, angle=75, range=7),
    dict(name="lune_salon", room="salon", group=1, type="spot", pos=(-9.6, 4.0, 5.2), target=(-5.35, 5.3, 1.55), color=(.50, .66, 1.0), energy=110, radius=.05, angle=13, range=16),
    dict(name="bougies_salon", room="salon", group=0, type="point", pos=(-2.76, 3.30, 1.07), color=(1.0, .56, .22), energy=.85, radius=.012, range=6),
    dict(name="foyer", room="axxam", group=0, type="point", pos=(1.25, 14.7, .16), color=(1.0, .43, .13), energy=2.3, radius=.09, range=10),
    dict(name="lune_axxam", room="axxam", group=1, type="spot", pos=(9.6, 14.2, 4.7), target=(3.2, 15.42, 2.30), color=(.50, .66, 1.0), energy=150, radius=.05, angle=5, range=16),
    dict(name="mesbah", room="axxam", group=2, type="point", pos=(2.62, 16.2, .50), color=(1.0, .56, .22), energy=.60, radius=.02, range=7),
]
W = 4 * math.pi ** 2
