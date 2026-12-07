# Headless Blender preview of a glTF: prints bounds (cm) and renders a 3/4 workbench image.
# Usage: Blender -b --python preview_gltf.py -- in.gltf out.png
import bpy, os, sys, mathutils
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
size = hi - lo
tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
print("BOUNDS_CM", [round(v * 100, 1) for v in size], "MIN_CM", [round(v * 100, 1) for v in lo], "TRIS", tris)
center = (lo + hi) / 2
r = max(size) * 1.6
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam)
cam.location = center + mathutils.Vector((r * 0.8, -r, r * 0.7))
cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
scene = bpy.context.scene
scene.camera = cam
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.color_type = "TEXTURE"
scene.display.shading.light = "FLAT" if os.environ.get("PREVIEW_FLAT") else "STUDIO"
scene.render.resolution_x = scene.render.resolution_y = int(sys.argv[sys.argv.index("--") + 3]) if len(sys.argv) > sys.argv.index("--") + 3 else 384
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
