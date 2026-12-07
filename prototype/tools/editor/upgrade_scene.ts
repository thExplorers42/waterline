// ExecuteEditorCode action: swap the room drill to the visual-upgrade assets in one pass.
// Idempotent: removes previous instances by name before instantiating.
const model = pluginSystem.findInterface(Editor.Model.IModel);
const project = model.project;
if (project.projectFile.toString().indexOf("specs-civic-") < 0) throw new Error("wrong project");
const scene = project.scene;
const am = project.assetManager;
const log: string[] = [];

function walk(o: any, fn: (o: any) => void) { fn(o); for (const c of o.children) walk(c, fn); }
function find(root: any, name: string): any { let r: any = null; walk(root, (o) => { if (!r && o.name === name) r = o; }); return r; }
function root(name: string): any { const r = scene.rootSceneObjects.find((o: any) => o.name === name); if (!r) throw new Error("no root " + name); return r; }
function asset(path: string, type: string): any {
  const a = am.assets.find((x: any) => x.fileMeta && x.fileMeta.sourcePath.toString() === path && x.type === type);
  if (!a) throw new Error("missing asset " + path + " " + type);
  return a;
}
function setT(o: any, p: number[] | null, r: number[] | null, s: number[] | null) {
  const t = o.localTransform;
  if (p) t.position = new vec3(p[0], p[1], p[2]);
  if (r) t.rotation = new vec3(r[0], r[1], r[2]);
  if (s) t.scale = new vec3(s[0], s[1], s[2]);
  o.localTransform = t;
}
function removeChild(parent: any, name: string) {
  for (const c of [...parent.children]) if (c.name === name) { c.destroy(); log.push("removed " + name); }
}
function place(prefabPath: string, parent: any, name: string, p: number[], r: number[], s?: number[]) {
  removeChild(parent, name);
  const o = scene.instantiatePrefab(asset(prefabPath, "ObjectPrefab"), parent);
  o.name = name;
  setT(o, p, r, s || null);
  log.push("placed " + name);
  return o;
}

const station = root("Drill Station");
removeChild(station, "Station Mesh");
place("RoomProps/Station.gltf", station, "Station Mesh", [0, 0, 0], [0, 0, 0]);
place("RoomProps/ShelfUnit.glb", station, "Shelf Mesh", [0, 0, -12], [0, 180, 0]);
const sweep = place("RoomProps/ContactRing.gltf", station, "FinaleSweep", [0, 160, -12], [0, 0, 0], [100 * 112, 100, 100 * 41]);
sweep.enabled = false;

const items: [string, string, number][] = [
  ["DocumentsItem", "RoomProps/DocumentsBox.glb", 10.25],
  ["MedicinesItem", "RoomProps/FirstAidTin.glb", 2.45],
  ["PhotoAlbumItem", "RoomProps/PhotoFrame.glb", 13.3],
  ["PowerStripItem", "RoomProps/PowerStrip.glb", 2.8],
];
for (const [host, path, half] of items) {
  const h = find(station, host);
  place(path, h, host + " Mesh", [0, -half, 0], [0, 180, 0]);
  const ring = place("RoomProps/ContactRing.gltf", h, "ContactRing", [0, -half, 0], [0, 0, 0], [3000, 100, 2000]);
  ring.enabled = false;
}

// Mid-row tag: a sibling of LowShelfTag with the same text style.
const low = find(station, "LowShelfTag");
let mid = find(station, "MidShelfTag");
if (!mid) {
  mid = scene.addSceneObject(station);
  mid.name = "MidShelfTag";
  const src = low.getComponent("Text");
  const t = mid.addComponent("Text");
  t.text = "80 cm";
  t.size = src.size;
  t.renderOrder = src.renderOrder;
  t.horizontalAlignment = src.horizontalAlignment;
  t.textFill.color = src.textFill.color;
  log.push("created MidShelfTag");
}

// Water: replace the mesh under the wired "Room Water" root and give the surface the shader-graph material.
const water = root("Room Water");
removeChild(water, "Scenes");
removeChild(water, "Water Mesh");
const wm = place("RoomProps/Water.gltf", water, "Water Mesh", [0, 0, 0], [0, 0, 0], [1, 1, 1]);
const waterMat = asset("Water/WaterSurfaceMaterial.mat", "Material");
const pass = waterMat.passInfos[0];
pass.blendMode = Editor.Assets.BlendMode.Normal;
pass.depthWrite = false;
pass.twoSided = true;
walk(wm, (o: any) => {
  for (const c of o.components) if (c.getTypeName() === "RenderMeshVisual") {
    if (o.name === "WaterSurface") c.mainMaterial = waterMat;
    c.renderOrder = o.name === "WaterSurface" ? 10 : 11;
    const m = c.mainMaterial;
    if (m && o.name !== "WaterSurface") m.passInfos[0].depthWrite = false;
  }
});

// Glow lines render after water and never write depth.
walk(station, (o: any) => {
  if (o.name === "WaterlineGlow" || o.name === "ContactRing" || o.name === "FinaleSweep") {
    walk(o, (q: any) => { for (const c of q.components) if (c.getTypeName() === "RenderMeshVisual") {
      c.renderOrder = 12; if (c.mainMaterial) c.mainMaterial.passInfos[0].depthWrite = false; } });
  }
});

// One font everywhere: Atkinson Hyperlegible (OFL). Bold for headers, regular for labels.
const regular = am.assets.find((a: any) => a.fileMeta && a.fileMeta.sourcePath.toString() === "Fonts/AtkinsonHyperlegible-Regular.ttf");
const bold = am.assets.find((a: any) => a.fileMeta && a.fileMeta.sourcePath.toString() === "Fonts/AtkinsonHyperlegible-Bold.ttf");
const headers = new Set(["DrillTitle", "DrillProgress", "SampleLabel", "SimulationNotice", "MarketLabel", "LibraryLabel"]);
let texts = 0;
for (const r of scene.rootSceneObjects) walk(r, (o: any) => {
  for (const c of o.components) if (c.getTypeName() === "Text") {
    const f = headers.has(o.name) ? bold : regular;
    if (f) c.font = f;
    c.renderOrder = 20;
    texts++;
  }
});
log.push("font set on " + texts + " texts (regular " + !!regular + ", bold " + !!bold + ")");

const onboarding = find(root("Flood Tabletop"), "OnboardingLine");
if (onboarding) onboarding.getComponent("Text").text = "Two fictional flood levels\nSee one life-size in your room";
return log.join("\n");
