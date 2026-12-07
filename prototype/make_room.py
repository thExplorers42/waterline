"""Build the real-scale room drill meshes (centimeters, +Y up, +Z toward the user).

Every mesh is authored in the same unlit, light palette as the tabletop street so
it reads on an additive display. Faces get a top/side shade so the boxes keep
their form without lighting. Regenerate from the worktree root with
`python3 prototype/make_room.py`.
"""

from json import dumps
from math import cos, sin, tau
from pathlib import Path

import make_street as mesh

BASE_COLORS = {
    # Station
    "mat": "8fd0c6", "mat_edge": "e2fbf6", "tick": "ffffff", "gauge": "b9d8e6", "tick_a": "ffd27a",
    "tick_b": "ff9e7a", "foot": "e9eef0",
    # Water
    "water": "54b8ff", "glow": "e6fdff", "wall": "6cc4ff",
}
ALPHA = {"water": 0.30, "glow": 0.95, "wall": 0.22}
OUT = Path(__file__).with_name("room")
# Poly Haven wooden_display_shelves_01 placed with its back at z -30.6 and front at z 6.6.
SHELF_W, SHELF_D, SHELF_Z = 107.8, 37.2, -12.0
LEVEL_A_CM, LEVEL_B_CM = 20, 55


def shade(hex_color, factor):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    return "".join(f"{max(0, min(255, round(v * factor))):02x}" for v in (r, g, b))


def palette():
    colors = {}
    for name, value in BASE_COLORS.items():
        colors[name] = value
        if name not in ALPHA:
            colors[name + "_side"] = shade(value, 0.80)
    return colors


def box(part, material, position, size):
    """Shaded box: top face uses the base colour, the sides a darker variant."""
    x, y, z = position
    width, height, depth = size
    if material in ALPHA:
        mesh.box(part, material, x, y, z, width, height, depth)
        return
    left, right = x - width / 2, x + width / 2
    near, far = z + depth / 2, z - depth / 2
    bottom = [(left, y, near), (right, y, near), (right, y, far), (left, y, far)]
    top = [(vx, y + height, vz) for vx, _, vz in bottom]
    mesh.quad(part, material, *top)
    mesh.quad(part, material + "_side", *reversed(bottom))
    for index in range(4):
        after = (index + 1) % 4
        side = material if index == 0 else material + "_side"  # front face stays bright
        mesh.quad(part, side, bottom[index], bottom[after], top[after], top[index])


def ring(part, material, radius, width, y, segments=64):
    for i in range(segments):
        a0, a1 = tau * i / segments, tau * (i + 1) / segments
        inner0 = (radius * cos(a0), y, radius * sin(a0))
        inner1 = (radius * cos(a1), y, radius * sin(a1))
        outer0 = ((radius + width) * cos(a0), y, (radius + width) * sin(a0))
        outer1 = ((radius + width) * cos(a1), y, (radius + width) * sin(a1))
        mesh.quad(part, material, inner0, inner1, outer1, outer0)


def outline(part, material, x0, z0, x1, z1, y, width):
    mesh.box(part, material, (x0 + x1) / 2, y, z0, x1 - x0 + width, 0.15, width)
    mesh.box(part, material, (x0 + x1) / 2, y, z1, x1 - x0 + width, 0.15, width)
    mesh.box(part, material, x0, y, (z0 + z1) / 2, width, 0.15, z1 - z0)
    mesh.box(part, material, x1, y, (z0 + z1) / 2, width, 0.15, z1 - z0)


def station():
    part = "DrillMat"
    box(part, "mat", (0, 0, 40), (124, 0.6, 30))
    outline(part, "mat_edge", -62, 25, 62, 55, 0.62, 0.9)


GAUGE_X, GAUGE_Z = -68, -12


def gauge():
    part = "DepthGauge"
    gx, gz = GAUGE_X, GAUGE_Z
    box(part, "gauge", (gx, 0, gz), (3.2, 122, 3.2))
    for y in range(0, 121, 5):
        major = y % 10 == 0
        box(part, "tick", (gx + (2.6 if major else 2.2), y - 0.25, gz + 1.7), (5 if major else 3.2, 0.5, 0.5))
    box(part, "tick_a", (gx + 3.2, LEVEL_A_CM - 0.4, gz + 1.8), (6.5, 0.8, 0.6))
    box(part, "tick_b", (gx + 3.2, LEVEL_B_CM - 0.4, gz + 1.8), (6.5, 0.8, 0.6))
    box(part, "foot", (gx, 0, gz), (12, 1.2, 12))


def water():
    part = "WaterSurface"
    segments = 96
    radius = 260
    for i in range(segments):
        a0, a1 = tau * i / segments, tau * (i + 1) / segments
        mesh.triangle(part, "water", (0, 0, 0),
                      (radius * cos(a1), 0, radius * sin(a1)),
                      (radius * cos(a0), 0, radius * sin(a0)))
    part = "WaterRim"
    ring(part, "glow", radius - 2, 2.5, 0.1, segments)
    part = "WaterSide"  # unit-height wall; the controller scales it to the water depth
    for i in range(segments):
        a0, a1 = tau * i / segments, tau * (i + 1) / segments
        p0 = (radius * cos(a0), 0, radius * sin(a0))
        p1 = (radius * cos(a1), 0, radius * sin(a1))
        mesh.quad(part, "wall", (p0[0], -1, p0[2]), (p1[0], -1, p1[2]), p1, p0)


def waterline_glow():
    """Bright line where the water surface meets the shelf unit and the gauge pole.

    The controller moves this node to the current water height.
    """
    part = "WaterlineGlow"
    w, d = SHELF_W / 2 + 0.8, SHELF_D / 2 + 0.8
    outline(part, "glow", -w, SHELF_Z - d, w, SHELF_Z + d, -0.1, 1.2)
    outline(part, "glow", GAUGE_X - 2.8, GAUGE_Z - 2.8, GAUGE_X + 2.8, GAUGE_Z + 2.8, -0.1, 1.0)


def contact_ring():
    """Unit (1 x 1 cm) glowing outline; the controller scales one per item to its footprint."""
    part = "ContactRing"
    outline(part, "glow", -0.5, -0.5, 0.5, 0.5, -0.05, 0.05)


def write(name, *factories):
    mesh.parts.clear()
    mesh.PALETTE = palette()
    for factory in factories:
        factory()
    used = {m for part in mesh.parts.values() for m in part}
    mesh.PALETTE = {k: v for k, v in mesh.PALETTE.items() if k in used}
    payload = mesh.export({k: v for k, v in ALPHA.items() if k in used})
    payload["asset"]["generator"] = "Where the Water Reaches - room drill"
    (OUT / f"{name}.gltf").write_text(dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for stale in OUT.glob("*.gltf"):
        stale.unlink()
    write("DrillStation", station, gauge, waterline_glow)
    write("RoomWater", water)
    write("ContactRing", contact_ring)
