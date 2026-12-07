# Fictional tabletop street for Where the Water Reaches, built fresh in Blender.
#   nice -n 10 Blender -b -t 4 --python build_street.py -- <texture_dir> <out.glb> [samples]
# Technique (from the visual-quality notes, not code): model in metres with bevelled edges,
# box-projected CC0 PBR textures, one Cycles bake of light + ambient occlusion into a single
# atlas, static parts merged into one node, and named nodes for what the Lens needs.
# Same footprint and node names as the earlier street (StreetBase, SampleAExtent, SampleBExtent),
# authored in centimetres with +Y up and +Z toward the viewer, converted to Blender metres.
import bmesh, bpy, json, math, os, struct, sys
from mathutils import Vector

TEX, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
SAMPLES = int(sys.argv[sys.argv.index("--") + 3]) if len(sys.argv) > sys.argv.index("--") + 3 else 48
CM = 0.01

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
static = []
materials = {}


def material(name, color, texture=None, tile_cm=4.0, mix=0.0):
    """Base colour = texture (box projected at miniature scale) blended toward a bright tint.

    `mix` pulls dark textures toward `color` so nothing goes near-black on the additive display.
    """
    if name in materials:
        return materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.8
    rgba = (*color, 1.0)
    if texture:
        coord = nodes.new("ShaderNodeTexCoord")
        mapping = nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (1 / (tile_cm * CM),) * 3
        image = nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(os.path.join(TEX, texture + ".jpg"))
        image.projection = "BOX"
        image.projection_blend = 0.25
        links.new(coord.outputs["Object"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], image.inputs["Vector"])
        blend = nodes.new("ShaderNodeMix")
        blend.data_type = "RGBA"
        blend.blend_type = "MIX"
        blend.inputs["Factor"].default_value = mix
        links.new(image.outputs["Color"], blend.inputs[6])
        blend.inputs[7].default_value = rgba
        tint = nodes.new("ShaderNodeMix")
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 0.35
        links.new(blend.outputs[2], tint.inputs[6])
        tint.inputs[7].default_value = rgba
        links.new(tint.outputs[2], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = rgba
    materials[name] = mat
    return mat


def to_blender(x, y, z):
    return Vector((x * CM, -z * CM, y * CM))


def add(obj, mat, bevel_cm=0.06):
    obj.data.materials.append(mat)
    if bevel_cm > 0:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel_cm * CM
        mod.segments = 2
        mod.limit_method = "ANGLE"
    static.append(obj)
    return obj


def box(mat, x, y, z, w, h, d, bevel_cm=0.06):
    """Box from its bottom-centre (x, y, z) in street cm; w along x, h up, d toward viewer."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=to_blender(x, y + h / 2, z))
    obj = bpy.context.active_object
    obj.scale = (w * CM, d * CM, h * CM)
    bpy.ops.object.transform_apply(scale=True)
    return add(obj, mat, min(bevel_cm, w / 3, h / 3, d / 3))


def cylinder(mat, x, y, z, radius, h, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius * CM, depth=h * CM,
                                        location=to_blender(x, y + h / 2, z))
    return add(bpy.context.active_object, mat, 0.03)


def blob(mat, x, y, z, radius):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius * CM, location=to_blender(x, y, z))
    obj = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    return add(obj, mat, 0)


def gable(mat, x, y, z, w, h, d):
    """Pitched roof prism, ridge along x."""
    bm = bmesh.new()
    pts = [(-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, -d / 2),
           (-w / 2, h, 0), (w / 2, h, 0)]
    v = [bm.verts.new(to_blender(x + px, y + py, z + pz)) for px, py, pz in pts]
    for face in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)):
        bm.faces.new([v[i] for i in face])
    mesh = bpy.data.meshes.new("gable")
    bm.normal_update()
    bm.to_mesh(mesh)
    obj = bpy.data.objects.new("gable", mesh)
    scene.collection.objects.link(obj)
    return add(obj, mat, 0.04)


def pediment(mat, x, y, z, w, h, d):
    """Triangular gable facing the viewer (classical front)."""
    bm = bmesh.new()
    front = [(-w / 2, 0), (w / 2, 0), (0, h)]
    vf = [bm.verts.new(to_blender(x + px, y + py, z + d / 2)) for px, py in front]
    vb = [bm.verts.new(to_blender(x + px, y + py, z - d / 2)) for px, py in front]
    bm.faces.new(vf)
    bm.faces.new(list(reversed(vb)))
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new([vf[i], vb[i], vb[j], vf[j]])
    mesh = bpy.data.meshes.new("pediment")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    obj = bpy.data.objects.new("pediment", mesh)
    scene.collection.objects.link(obj)
    return add(obj, mat, 0.03)


# ---------- palette (bright, warm; nothing near-black for the additive display) ----------
stone = material("stone", (0.78, 0.76, 0.72), "concrete_floor_02", 6, 0.35)
rim = material("rim", (0.86, 0.92, 0.93))
paving = material("paving", (0.86, 0.80, 0.68), "rectangular_paving", 2.2, 0.25)
asphalt = material("asphalt", (0.50, 0.55, 0.58), "asphalt_02", 5, 0.45)
kerb = material("kerb", (0.88, 0.88, 0.86), "concrete_floor_02", 3, 0.3)
marking = material("marking", (0.98, 0.92, 0.72))
river = material("river", (0.40, 0.70, 0.88))
river_glint = material("river_glint", (0.75, 0.92, 1.0))
grass = material("grass", (0.46, 0.72, 0.36), "leafy_grass", 4, 0.3)
brick = material("brick", (0.82, 0.48, 0.38), "red_brick_03", 3.2, 0.2)
plaster = material("plaster", (0.95, 0.90, 0.80), "painted_plaster_wall", 4, 0.3)
plaster_blue = material("plaster_blue", (0.70, 0.84, 0.92), "painted_plaster_wall", 4, 0.45)
plaster_pink = material("plaster_pink", (0.95, 0.78, 0.72), "painted_plaster_wall", 4, 0.45)
roof = material("roof", (0.80, 0.52, 0.40), "clay_roof_tiles", 2.4, 0.25)
roof_grey = material("roof_grey", (0.66, 0.74, 0.78), "concrete_floor_02", 3, 0.4)
glass = material("glass", (0.62, 0.80, 0.90))
awning_a = material("awning_a", (0.99, 0.86, 0.58))
awning_b = material("awning_b", (0.86, 0.36, 0.32))
wood = material("wood", (0.80, 0.62, 0.42), "wood_planks", 3, 0.3)
leaf = material("leaf", (0.36, 0.66, 0.30))
trunk = material("trunk", (0.62, 0.48, 0.36))
produce = [material("produce_o", (1.0, 0.62, 0.22)), material("produce_g", (0.58, 0.85, 0.36)),
           material("produce_r", (0.95, 0.36, 0.32))]
lamp = material("lamp", (0.80, 0.84, 0.86))
lamp_glow = material("lamp_glow", (1.0, 0.95, 0.78))

# ---------- base, river, road ----------
box(stone, 0, -3, 0, 54, 2.8, 33, 0.25)
box(rim, 0, -0.8, 0, 54.2, 0.6, 33.2, 0.12)
box(paving, 0, -0.2, 0, 53.5, 0.2, 32.5)
box(river, -23.4, -0.1, 0, 6.8, 0.12, 32.5, 0)
for z in (-13, -5, 3, 12):
    box(river_glint, -24, 0.03, z, 3.3, 0.02, 0.13, 0)
    box(river_glint, -22, 0.03, z + 2, 1.5, 0.02, 0.13, 0)
box(kerb, -19.6, 0, 0, 0.8, 0.35, 32.5)
box(asphalt, 1, 0, 0, 6.6, 0.08, 32.5, 0)
for x in (-2.55, 4.55):
    box(kerb, x, 0, 0, 0.45, 0.3, 32.5)
for z in range(-14, 16, 4):
    box(marking, 1, 0.08, z, 0.17, 0.03, 1.6, 0)
for x in (-1.3, -0.5, 0.3, 1.1, 1.9, 2.7, 3.5):
    box(marking, x, 0.08, 1.8, 0.42, 0.03, 1.5, 0)

# ---------- park with trees and benches ----------
box(grass, 14.8, 0, 10.4, 12.4, 0.12, 8.2, 0.05)
box(kerb, 14.8, 0, 14.6, 12.6, 0.22, 0.3)
for tx, tz, r in ((11.5, 8.0, 1.5), (16.0, 12.4, 1.8), (19.2, 8.6, 1.4), (13.2, 12.8, 1.2)):
    cylinder(trunk, tx, 0.1, tz, 0.22, 2.4, 8)
    blob(leaf, tx, 3.0, tz, r)
    blob(leaf, tx + r * 0.45, 2.6, tz + r * 0.2, r * 0.7)
for bx in (14.0, 17.6):
    box(wood, bx, 0.45, 10.4, 1.8, 0.12, 0.6, 0.03)
    box(lamp, bx - 0.7, 0.1, 10.4, 0.12, 0.35, 0.5, 0)
    box(lamp, bx + 0.7, 0.1, 10.4, 0.12, 0.35, 0.5, 0)

# ---------- terrace houses along the far side (gives it a street) ----------
for i, (hx, mat) in enumerate(((-15.5, plaster_pink), (-11.2, plaster), (-6.9, plaster_blue))):
    box(paving, hx, 0, -11.5, 4.2, 0.25, 6.5, 0.05)
    box(mat, hx, 0.25, -12, 4.0, 4.6, 5.0, 0.08)
    gable(roof, hx, 4.85, -12, 4.3, 1.8, 5.4)
    box(glass, hx - 0.9, 1.0, -9.47, 0.9, 1.3, 0.08, 0)
    box(glass, hx + 0.9, 2.8, -9.47, 0.9, 1.1, 0.08, 0)
    box(wood, hx + 0.9, 0.25, -9.47, 0.9, 1.6, 0.08, 0)

# ---------- MARKET: brick hall, striped awning, produce stalls ----------
box(paving, -10.5, 0, 8.2, 11, 0.30, 8.4, 0.08)
box(brick, -10.5, 0.30, 7.0, 8.8, 4.4, 5.0, 0.1)
box(plaster, -10.5, 4.7, 7.0, 9.2, 0.45, 5.4, 0.08)
gable(roof, -10.5, 5.15, 7.0, 9.6, 1.6, 5.8)
for gx in (-13.4, -10.5, -7.6):
    box(glass, gx, 1.2, 9.52, 1.6, 2.2, 0.08, 0)
    box(plaster, gx, 3.4, 9.52, 1.9, 0.25, 0.12, 0)
for index in range(8):
    box(awning_a if index % 2 == 0 else awning_b, -14.35 + 1.1 * index, 3.25, 10.5, 1.1, 0.22, 1.6, 0.02)
for sx, crates in ((-13.2, (0, 1, 2)), (-7.8, (2, 0, 1))):
    box(wood, sx, 0.30, 11.4, 3.0, 0.9, 1.3, 0.05)
    for j, c in enumerate(crates):
        box(wood, sx - 1.0 + j * 1.0, 1.2, 11.4, 0.9, 0.35, 0.9, 0.03)
        box(produce[c], sx - 1.0 + j * 1.0, 1.5, 11.4, 0.75, 0.22, 0.75, 0.08)

# ---------- LIBRARY: classical portico with steps, columns and pediment ----------
box(paving, 13, 0, -6, 13, 0.28, 9, 0.06)
for k, (w, d) in enumerate(((7.4, 3.4), (6.6, 2.8), (5.8, 2.2))):
    box(plaster, 13, 0.28 + k * 0.25, -0.9 - k * 0.15, w, 0.25, d, 0.04)
box(plaster, 13, 0.28, -6.2, 10.8, 5.4, 7, 0.12)
box(roof_grey, 13, 5.68, -6.2, 11.4, 0.5, 7.6, 0.1)
for cx in (10.3, 12.1, 13.9, 15.7):
    cylinder(plaster, cx, 1.03, -1.3, 0.36, 3.7, 16)
    box(plaster, cx, 4.73, -1.3, 1.0, 0.25, 1.0, 0.04)
box(plaster, 13, 4.98, -1.6, 7.2, 0.45, 1.9, 0.06)
pediment(plaster, 13, 5.43, -1.6, 7.2, 1.6, 1.9)
box(glass, 13, 1.03, -2.75, 1.8, 3.0, 0.08, 0)
for x in (8.9, 17.1):
    box(glass, x, 1.6, -2.72, 1.0, 2.6, 0.08, 0)

# ---------- street lamps ----------
for lx, lz in ((-3.4, -12), (-3.4, 0), (-3.4, 12), (5.4, -6), (5.4, 6)):
    cylinder(lamp, lx, 0.3, lz, 0.09, 4.2, 8)
    blob(lamp_glow, lx, 4.6, lz, 0.35)

# ---------- merge, unwrap, bake light + AO into one atlas ----------
bpy.ops.object.select_all(action="DESELECT")
for obj in static:
    obj.select_set(True)
bpy.context.view_layer.objects.active = static[0]
bpy.ops.object.convert(target="MESH")
bpy.ops.object.join()
street = bpy.context.active_object
street.name = "StreetBase"
# Faces pointing down are never seen on a tabletop: drop them so the atlas spends texels on what shows.
bm = bmesh.new()
bm.from_mesh(street.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9], context="FACES")
bm.to_mesh(street.data)
bm.free()
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
bpy.ops.object.mode_set(mode="OBJECT")

SIZE = 2048
atlas = bpy.data.images.new("StreetAtlas", SIZE, SIZE)
for mat in street.data.materials:
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = atlas
    mat.node_tree.nodes.active = node

world = bpy.data.worlds.new("bake")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.25
scene.world = world
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(10), math.radians(-35)))
bpy.context.active_object.data.energy = 2.8
bpy.context.active_object.data.angle = math.radians(12)
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.device = "CPU"
scene.view_settings.view_transform = "Standard"
bpy.ops.object.select_all(action="DESELECT")
street.select_set(True)
bpy.context.view_layer.objects.active = street
scene.render.bake.margin = 6
bpy.ops.object.bake(type="COMBINED")
atlas.filepath_raw = os.path.join(os.path.dirname(OUT), "StreetAtlas.png")
atlas.file_format = "PNG"
atlas.save()

# One unlit material showing the baked atlas.
baked = bpy.data.materials.new("StreetBaked")
baked.use_nodes = True
bsdf = baked.node_tree.nodes["Principled BSDF"]
tex = baked.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = atlas
baked.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.9
street.data.materials.clear()
street.data.materials.append(baked)

# ---------- simulated flood extents: separate translucent nodes, not baked ----------
flood_mat = bpy.data.materials.new("flood")
flood_mat.use_nodes = True
fb = flood_mat.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0.32, 0.68, 1.0, 1)
fb.inputs["Alpha"].default_value = 0.5
flood_mat.surface_render_method = "BLENDED" if hasattr(flood_mat, "surface_render_method") else None
edge_mat = bpy.data.materials.new("edge")
edge_mat.use_nodes = True
edge_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.95, 1.0, 1)


def flood(name, outline):
    bm = bmesh.new()
    y = 0.38
    for (x1, z1), (x2, z2) in zip(outline, outline[1:]):
        quad = [bm.verts.new(to_blender(*p)) for p in ((-19, y, z1), (x1, y, z1), (x2, y, z2), (-19, y, z2))]
        bm.faces.new(quad).material_index = 0
        length = math.hypot(x2 - x1, z2 - z1)
        dx, dz = (z1 - z2) / length * 0.2, (x2 - x1) / length * 0.2
        e = [bm.verts.new(to_blender(*p)) for p in ((x1 - dx, y + 0.06, z1 - dz), (x1 + dx, y + 0.06, z1 + dz),
                                                     (x2 + dx, y + 0.06, z2 + dz), (x2 - dx, y + 0.06, z2 - dz))]
        bm.faces.new(e).material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    mesh.materials.append(flood_mat)
    mesh.materials.append(edge_mat)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)


flood("SampleAExtent", [(0.1, 16.25), (-1, 10), (0.8, 5), (2.6, 1), (1.5, -4), (-1.2, -9), (0.4, -16.25)])
flood("SampleBExtent", [(4.6, 16.25), (5.7, 10), (8.7, 5), (13.2, 1), (15.7, -3), (11.9, -8), (6.2, -16.25)])

for obj in list(scene.objects):
    if obj.type == "LIGHT":
        bpy.data.objects.remove(obj, do_unlink=True)
print("STREET tris", sum(len(p.vertices) - 2 for p in street.data.polygons))
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True, export_image_format="JPEG",
                          export_jpeg_quality=90)


def patch_glb(path):
    """Mark the baked material unlit (light is already in the atlas) and the flood material blended."""
    data = open(path, "rb").read()
    magic, version, _ = struct.unpack_from("<III", data, 0)
    json_len, json_type = struct.unpack_from("<II", data, 12)
    doc = json.loads(data[20:20 + json_len].decode())
    rest = data[20 + json_len:]
    doc.setdefault("extensionsUsed", [])
    if "KHR_materials_unlit" not in doc["extensionsUsed"]:
        doc["extensionsUsed"].append("KHR_materials_unlit")
    for mat in doc.get("materials", []):
        if mat["name"] in ("StreetBaked", "edge"):
            mat.setdefault("extensions", {})["KHR_materials_unlit"] = {}
        if mat["name"] == "flood":
            mat["alphaMode"] = "BLEND"
            mat.setdefault("extensions", {})["KHR_materials_unlit"] = {}
            mat["doubleSided"] = True
    blob = json.dumps(doc, separators=(",", ":")).encode()
    blob += b" " * ((4 - len(blob) % 4) % 4)
    total = 12 + 8 + len(blob) + len(rest)
    open(path, "wb").write(struct.pack("<III", magic, version, total) + struct.pack("<II", len(blob), json_type) + blob + rest)


patch_glb(OUT)
print("STREET written", OUT)
