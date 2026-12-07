# Prints loose parts of a GLB with their bounds (in source units), largest first.
import bpy, bmesh, sys
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    seen, parts = set(), []
    for f in bm.faces:
        if f.index in seen: continue
        stack, comp = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); stack.append(h)
        vs = {v for g in comp for v in g.verts}
        lo = [min(v.co[i] for v in vs) for i in range(3)]; hi = [max(v.co[i] for v in vs) for i in range(3)]
        parts.append((len(comp), [round(a, 3) for a in lo], [round(b, 3) for b in hi]))
    parts.sort(reverse=True)
    print("OBJ", o.name, "parts", len(parts))
    for p in parts[:12]: print("PART", p)
