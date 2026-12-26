"""Blender axes (metres, z up) to Unreal axes (centimetres, y mirrored). Nothing but the standard library: the Python of Unreal has no numpy."""
import math


def ue(v):                                                  # Blender metres -> Unreal centimetres
    return [round(v[0] * 100, 4), round(-v[1] * 100, 4), round(v[2] * 100, 4)]


def quat(rx, ry, rz):
    """Euler angles of Blender (x, then y, then z, degrees) -> (x, y, z, w) in Unreal axes: the y axis is mirrored."""
    def mul(a, b):
        return (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])
    q = (0, 0, 0, 1)
    for k, d in enumerate((rx, ry, rz)):
        h = math.radians(d) / 2; e = [0, 0, 0, math.cos(h)]; e[k] = math.sin(h); q = mul(e, q)
    return [round(c, 6) for c in (-q[0], q[1], -q[2], q[3])]
