"""Generate the fictional tabletop scene as a self-contained glTF file."""

from base64 import b64encode
from collections import defaultdict
from json import dumps
from math import hypot
from pathlib import Path
from struct import iter_unpack, pack

# Geometry is authored in centimeters, with +Y up and +Z toward the viewer.
PALETTE = {
    "base": "48636d", "rim": "adc5c7", "ground": "779280",
    "road": "526971", "paving": "c7b896", "marking": "f3ddaa",
    "river": "235b80", "river_detail": "5dabcb", "park": "91ab71",
    "market": "d17b57", "awning": "fcd08d", "red": "9f514d",
    "library": "e8d4a7", "roof": "7ca5ae", "glass": "477685",
    "flood": "389bea", "edge": "a5edff",
}

parts = {}


def triangle(part, material, *vertices):
    parts.setdefault(part, defaultdict(list))[material].extend(vertices)


def quad(part, material, a, b, c, d):
    triangle(part, material, a, b, c)
    triangle(part, material, a, c, d)


def box(part, material, x, y, z, width, height, depth):
    left, right = x - width / 2, x + width / 2
    near, far = z + depth / 2, z - depth / 2
    bottom = [(left, y, near), (right, y, near), (right, y, far), (left, y, far)]
    top = [(vx, y + height, vz) for vx, _, vz in bottom]
    quad(part, material, *top)
    quad(part, material, *reversed(bottom))
    for index in range(4):
        after = (index + 1) % 4
        quad(part, material, bottom[index], bottom[after], top[after], top[index])


def flood(part, outline):
    surface_height = 0.38
    for (x1, z1), (x2, z2) in zip(outline, outline[1:]):
        quad(part, "flood", (-19, surface_height, z1), (x1, surface_height, z1),
             (x2, surface_height, z2), (-19, surface_height, z2))
        length = hypot(x2 - x1, z2 - z1)
        dx, dz = (z1 - z2) / length * 0.20, (x2 - x1) / length * 0.20
        y = surface_height + 0.06
        quad(part, "edge", (x1 - dx, y, z1 - dz), (x1 + dx, y, z1 + dz),
             (x2 + dx, y, z2 + dz), (x2 - dx, y, z2 - dz))
        # Round the joins with small overlapping squares.
        box(part, "edge", x1, y - 0.04, z1, 0.41, 0.04, 0.41)


def street():
    part = "StreetBase"
    box(part, "base", 0, -3, 0, 54, 2.8, 33)
    box(part, "rim", 0, -0.8, 0, 54, 0.6, 33)
    box(part, "ground", 0, -0.2, 0, 53.5, 0.2, 32.5)
    box(part, "river", -23.4, 0, 0, 6.8, 0.06, 32.5)
    box(part, "paving", -19.6, 0, 0, 0.8, 0.13, 32.5)
    for z in (-13, -5, 3, 12):
        box(part, "river_detail", -24, 0.06, z, 3.3, 0.02, 0.13)
        box(part, "river_detail", -22, 0.06, z + 2, 1.5, 0.02, 0.13)
    box(part, "road", 1, 0, 0, 6.6, 0.08, 32.5)
    for x in (-3, 5):
        box(part, "paving", x, 0, 0, 1.3, 0.22, 32.5)
    for z in range(-14, 16, 4):
        box(part, "marking", 1, 0.08, z, 0.17, 0.03, 1.6)
    for x in (-1.3, -0.5, 0.3, 1.1, 1.9, 2.7, 3.5):
        box(part, "marking", x, 0.08, 1.8, 0.42, 0.03, 1.5)
    box(part, "park", 14.8, 0, 10.4, 12.4, 0.1, 8.2)
    box(part, "paving", 10.2, 0, 10.4, 1.1, 0.13, 8.2)

    part = "Market"
    box(part, "paving", -10.5, 0, 8.2, 11, 0.30, 8.4)
    box(part, "market", -10.5, 0.30, 7.6, 8.8, 4.2, 5.1)
    box(part, "red", -10.5, 4.5, 7.6, 9.4, 0.55, 5.7)
    box(part, "glass", -10.5, 0.30, 10.17, 2.5, 2.8, 0.11)
    for index in range(8):
        box(part, "awning" if index % 2 == 0 else "red",
            -14.35 + 1.1 * index, 3.25, 10.6, 1.1, 0.28, 1.5)

    part = "Library"
    box(part, "paving", 13, 0, -6, 13, 0.28, 9)
    box(part, "paving", 13, 0, -0.5, 6.2, 0.23, 2.8)
    box(part, "library", 13, 0.23, -0.8, 5.5, 0.30, 2.0)
    box(part, "library", 13, 0.53, -1.15, 4.9, 0.32, 1.1)
    box(part, "library", 13, 0.28, -5.5, 10.8, 5.35, 7)
    box(part, "roof", 13, 5.63, -5.5, 11.4, 0.62, 7.6)
    box(part, "glass", 13, 0.85, -1.97, 2.2, 3.3, 0.12)
    for x in (8.9, 10.5, 15.5, 17.1):
        box(part, "glass", x, 2.05, -1.97, 1.05, 1.8, 0.12)
    for x in (10.7, 15.3):
        box(part, "library", x, 0.53, -1.25, 0.38, 4.0, 0.38)
    box(part, "roof", 13, 4.53, -1.3, 5.4, 0.3, 1.6)

    flood("SampleAExtent", [(0.1, 16.25), (-1, 10), (0.8, 5), (2.6, 1),
                            (1.5, -4), (-1.2, -9), (0.4, -16.25)])
    flood("SampleBExtent", [(4.6, 16.25), (5.7, 10), (8.7, 5), (13.2, 1),
                            (15.7, -3), (11.9, -8), (6.2, -16.25)])


def linear(channel):
    srgb = int(channel, 16) / 255
    return srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4


def export(alpha_by_material=None):
    if alpha_by_material is None:
        alpha_by_material = {"flood": 0.47}
    materials = []
    for name, color in PALETTE.items():
        rgba = [linear(color[index:index + 2]) for index in (0, 2, 4)]
        rgba.append(alpha_by_material.get(name, 1))
        material = {
            "name": name, "doubleSided": True,
            "extensions": {"KHR_materials_unlit": {}},
            "pbrMetallicRoughness": {"baseColorFactor": rgba, "metallicFactor": 0},
        }
        if name in alpha_by_material:
            material["alphaMode"] = "BLEND"
        materials.append(material)
    material_index = {name: index for index, name in enumerate(PALETTE)}

    meshes, nodes, accessors, views = [], [], [], []
    buffer = bytearray()
    for name, by_material in parts.items():
        primitives = []
        for material, vertices in by_material.items():
            # Round bounds to the same float32 values stored in the buffer.
            data = pack(f"<{3 * len(vertices)}f",
                        *(value / 100 for point in vertices for value in point))
            positions = list(iter_unpack("<3f", data))
            axes = list(zip(*positions))
            views.append({"buffer": 0, "byteOffset": len(buffer),
                          "byteLength": len(data), "target": 34962})
            accessors.append({
                "bufferView": len(views) - 1, "componentType": 5126,
                "type": "VEC3", "count": len(vertices),
                "min": [min(axis) for axis in axes], "max": [max(axis) for axis in axes],
            })
            buffer.extend(data)
            primitives.append({"attributes": {"POSITION": len(accessors) - 1},
                               "material": material_index[material]})
        nodes.append({"name": name, "mesh": len(meshes)})
        meshes.append({"name": name, "primitives": primitives})

    payload = b64encode(buffer).decode("ascii")
    return {
        "asset": {"version": "2.0", "generator": "Where the Water Reaches"},
        "extensionsUsed": ["KHR_materials_unlit"],
        "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes, "materials": materials, "meshes": meshes,
        "accessors": accessors, "bufferViews": views,
        "buffers": [{"byteLength": len(buffer),
                     "uri": f"data:application/octet-stream;base64,{payload}"}],
    }


if __name__ == "__main__":
    street()
    output = Path(__file__).with_name("TabletopStreet.gltf")
    output.write_text(dumps(export(), separators=(",", ":")) + "\n", encoding="utf-8")
