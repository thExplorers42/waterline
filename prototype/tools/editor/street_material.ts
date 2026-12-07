// ExecuteEditorCode: prepare the Unlit material StreetLayers clones (Normal blend, two-sided, base texture on).
const project = pluginSystem.findInterface(Editor.Model.IModel).project;
if (project.projectFile.toString().indexOf("specs-civic-") < 0) throw new Error("wrong project");
const am = project.assetManager;
const mat = am.assets.find((a: any) => a.name === "StreetUnlit" && a.type === "Material");
if (!mat) throw new Error("no StreetUnlit");
const tex = am.assets.find((a: any) => a.type === "FileTexture" && a.name.indexOf("StreetAtlas") >= 0)
  || am.assets.find((a: any) => a.type === "FileTexture");
const pass = mat.passInfos[0];
const defines = [...pass.defines];
if (defines.indexOf("ENABLE_BASE_TEX") < 0) defines.push("ENABLE_BASE_TEX");
pass.defines = defines;
pass.baseTex = tex;
pass.blendMode = Editor.Assets.BlendMode.Normal;
pass.twoSided = true;
pass.depthWrite = false;
return { mat: mat.id.toString(), tex: tex ? tex.name : null, defines: [...pass.defines] };
