# Builds the room props for Where the Water Reaches from CC0 / generated sources.
#   Blender -b --python build_room_props.py -- <sources_dir> <out_dir>
# Written fresh for this project. Technique notes (not code) from the asset-pipeline guide:
# real-world scale in metres, ground at 0, remove a generator's ground slab, explicit
# non-metal PBR, and brighter albedo because the SPECS display is additive (dark = transparent).
# Each prop is exported facing glTF +Z (raw convention); CLAD normalize_glb.js then bakes
# yaw 180 to Lens Studio forward (-Z) and stamps it canonical.
import bmesh, bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector

SOURCES, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
TEX = os.path.join(OUT, "_tex")
os.makedirs(TEX, exist_ok=True)

# name: source file, rotation about Blender Z (deg) so the front faces -Y (glTF +Z),
# uniform scale to real size, albedo lift (0 = untouched), roughness, slab removal.
PROPS = {
    "ShelfUnit": dict(src="wooden_display_shelves_01/wooden_display_shelves_01.gltf", rot=-90, scale=1.0, lift=0.55, rough=0.7),
    "DocumentsBox": dict(src="cardboard_box_01/cardboard_box_01.gltf", rot=90, scale=0.6, lift=0.6, rough=0.85),
    "FirstAidTin": dict(src="medical_box/medical_box.gltf", rot=0, scale=0.5, lift=0.5, rough=0.5),
    "PhotoFrame": dict(src="standing_picture_frame_02/standing_picture_frame_02.gltf", rot=-90, scale=1.0, lift=0.25, rough=0.5),
    "PowerStrip": dict(src="power_strip.glb", rot=0, scale=0.30, lift=0.0, rough=0.45, deslab=True),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def joined_mesh(path):
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            o.select_set(False)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.parent = None
    obj.matrix_world = obj.matrix_world.copy()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.context.scene.objects):
        if o is not obj:
            bpy.data.objects.remove(o, do_unlink=True)
    return obj


def remove_ground_slab(obj):
    """Delete loose parts that are wide and paper-thin: the generator's baked ground plate."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    seen, doomed, parts, slab_top = set(), [], [], -1e9
    width = max(obj.dimensions.x, obj.dimensions.y)
    floor = min(v.co.z for v in bm.verts)
    for face in bm.faces:
        if face.index in seen:
            continue
        stack, part = [face], []
        seen.add(face.index)
        while stack:
            f = stack.pop()
            part.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        stack.append(g)
        zs = [v.co.z for f in part for v in f.verts]
        xs = [v.co.x for f in part for v in f.verts]
        ys = [v.co.y for f in part for v in f.verts]
        parts.append((part, min(zs), max(zs)))
        flat = max(zs) - min(zs) < 0.035 * width
        if flat and min(zs) < floor + 0.01 * width and max(max(xs) - min(xs), max(ys) - min(ys)) > 0.9 * width:
            doomed.extend(part)
            slab_top = max(slab_top, max(zs))
    print("DESLAB width", round(width, 3), "slab_top", round(slab_top, 3), "parts", len(parts))
    # Slivers of the plate that broke off: everything lying flat at plate height.
    for part, low, high in parts:
        if high < slab_top + 0.006 * width:
            doomed.extend(part)
    bmesh.ops.delete(bm, geom=list(set(doomed)), context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    print("DESLAB removed faces", len(set(doomed)))


def lift_albedo(image, amount, name):
    """Brighten darks more than lights: p' = 1 - (1 - p)^(1 + amount*2). Keeps texture detail."""
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    rgba = pixels.reshape(-1, 4)
    rgba[:, :3] = 1.0 - np.power(1.0 - np.clip(rgba[:, :3], 0, 1), 1.0 + amount * 2.0)
    out = bpy.data.images.new(name, image.size[0], image.size[1], alpha=True)
    out.pixels.foreach_set(rgba.reshape(-1))
    out.filepath_raw = os.path.join(TEX, name + ".png")
    out.file_format = "PNG"
    out.save()
    return out


def finish_materials(obj, spec, name):
    for index, slot in enumerate(obj.material_slots):
        mat = slot.material
        if not mat or not mat.use_nodes:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        # glTF metallic/roughness maps would override the factors; drop them for a clean non-metal.
        for socket_name in ("Metallic", "Roughness"):
            for link in list(bsdf.inputs[socket_name].links):
                mat.node_tree.links.remove(link)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = spec["rough"]
        base = bsdf.inputs["Base Color"]
        if spec["lift"] > 0 and base.links:
            node = base.links[0].from_node
            if node.type == "TEX_IMAGE" and node.image:
                node.image = lift_albedo(node.image, spec["lift"], f"{name}_{index}_albedo")


def place(obj, spec):
    obj.matrix_world = Matrix.Rotation(math.radians(spec["rot"]), 4, "Z") @ Matrix.Scale(spec["scale"], 4)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    corners = [Vector(c) for c in obj.bound_box]
    lo = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    hi = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    shift = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    obj.data.transform(Matrix.Translation(shift))
    obj.data.update()
    size = hi - lo
    print("BUILT", obj.name, "cm", [round(v * 100, 1) for v in size], "tris",
          sum(len(p.vertices) - 2 for p in obj.data.polygons))


def shade_smooth_by_angle(obj):
    bpy.context.view_layer.objects.active = obj
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        bpy.ops.object.shade_smooth()


names = sys.argv[sys.argv.index("--") + 3:] or list(PROPS)
for name in names:
    spec = PROPS[name]
    reset()
    obj = joined_mesh(os.path.join(SOURCES, spec["src"]))
    obj.name = name
    if spec.get("deslab"):
        remove_ground_slab(obj)
        shade_smooth_by_angle(obj)
    finish_materials(obj, spec, name)
    place(obj, spec)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB",
                              use_selection=False, export_yup=True, export_image_format="JPEG",
                              export_jpeg_quality=88)
