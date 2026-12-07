---
status: draft
---

# Devpost submission draft: Waterline

## Project name
Waterline

(Lens Studio project folder: Where the Water Reaches)

## Tagline
See the flood before it finds you.

## Inspiration
Flood risk usually reaches people as a colour on a map and a number like "55 cm". The number is accurate, but it isn't felt. People don't picture it against their own sofa, so the papers stay in the bottom drawer and the power strip stays on the floor. Glasses can draw at real size, in the place where the thing would happen. We wanted the number to become a line on your own wall.

## What it does
- **Street model (hub).** A tabletop model of a fictional street compares two fictional flood samples, A (20 cm) and B (55 cm). One pinch switches between them.
- **"See it in my room" (hero).** Simulated water spreads across your real floor and rises to the sample level at real scale, with a glowing waterline.
- **The drill.** You lift four household items into a cube shelf unit above the line: a Documents box, a First aid tin, a Photos frame and a Power strip.
  - Each item's label changes from "under water" to "dry", and the counter shows **Ready n/4**.
  - At sample B, the lowest cubes flood, so you move things higher.
  - When everything is dry, four rising bells play and a light sweeps the shelf.
  - You can reset, or try the other level.
- **Street layer.** Toggles over the same outdoor space:
  - **Heat:** a sample surface-temperature tint, with shade shown cooler.
  - **Air:** a haze set by a sample AQI.
  - **Flood:** depth markers.
  - **Reports:** citizen report pins with "Share to city map (simulated)".

**Who it's for:** people in flood-prone ground-floor homes, and the community groups and city teams who run preparedness sessions with them.

**Honesty:** all data is fictional sample data, labeled in the scene ("Simulated water · not a forecast"). Nothing is a forecast, and nothing is sent anywhere.

## How we built it
- **Tools:** Lens Studio 5.25.1 for SPECS 27, with Interaction Kit 4.0.0, UIKit 4.0.0 and LEAF 4.0.0.
- **CLAD and the Lens Studio MCP.** Coding agents built the Lens through the CLAD plugin (ls-clad 1.1.0) and the Lens Studio MCP. They used:
  - `ExecuteEditorCode`, `VirtualScene` and `asset-graphql` to build the scene.
  - `RecompileTypeScriptTool` after every script change.
  - `PreviewInteractTool`, `MovePreviewCamera`, `CapturePanelScreenshotTool` and `QueryRuntimeSceneTool` to check the preview.
- **CLAD skills followed:**
  - **scene-construction, materials and shader-graph.** The water is a custom code-node shader with animated normals, fresnel, a caustic shimmer, glints and a rim fade.
  - **build-mesh.** Every external GLB was normalized and orientation-checked.
  - **build-sfx.** All nine sounds were synthesized offline.
  - **LEAF.** Three scenarios: `compare_fictional_flood_extents`, `room_drill_full_loop` and `street_layers_full_loop`; all three passed three runs in a row.
- **Assets:**
  - Poly Haven CC0 models (shelves, cardboard box, medical box, picture frame) and textures.
  - A power strip generated with Azure AI Foundry FLUX.2-pro → TRELLIS (MIT) → Blender.
  - A street model built fresh from a Blender script, with bevels and a Cycles light bake.
  - The Atkinson Hyperlegible font.
- **Floor height.** A depth hit-test finds the floor. Where Preview returns nothing, the Lens assumes 150 cm below the eyes and says "floor (assumed)".

## Challenges we ran into
- **Additive display.** Black renders transparent, so dark water simply vanished. We rebuilt the water around a bright rim, glints and a glowing waterline, and lifted the albedo of every prop.
- **No floor in Preview.** The depth hit-test returns nothing in Lens Studio Preview, so we added a labeled assumed-floor fallback.
- **Making a drill feel like a product.** The first version was a chart with a button. Getting there took a start state, one clear verb, a recovery path for missed drops, a reason to try the second level, and a finale.
- **Preview scenes.** Lens Studio's preview scenes are fixed, so we chose Evening Room and Evening Outdoor and dressed them only with props the Lens itself places.

## Accomplishments that we're proud of
- The moment the water reaches the shelf at real scale is readable in seconds, with no explanation.
- The full loop runs end to end in Interactive Preview with the mouse: start, the drill, missed-drop recovery, sample B, the finale, and reset.
- LEAF: all three scenarios passed three runs in a row in Preview (9/9); the room drill takes 53–59 s per run (results in `evidence/winning-pass/`).
- Every stand-in is labeled in the scene, next to what it describes.

## What we learned
- Real scale is the message. The same number reads as a statistic on a map and as a decision in a room.
- On an additive display, good visuals come from light and edges, not from dark materials.
- Labeling a guess (the assumed floor, the simulated share) builds more trust than hiding it.
- LEAF made it safe to keep changing the core loop.

## What's next
- Test on SPECS hardware: real floor detection, comfort, and walking around the shelf.
- Replace the samples with real local flood-depth data, labeled clearly. This needs a data partner and careful wording, since it must not read as a forecast.
- Let groups share street-layer report pins in a real workshop session (sharing is simulated today).
- Add more household items and more room types.

## Built with
Lens Studio, SPECS, Interaction Kit, UIKit, LEAF, CLAD, Lens Studio MCP, TypeScript, Blender, Poly Haven, Azure AI Foundry (FLUX.2-pro), TRELLIS, Hugging Face Spaces

## Links (to fill)
- Video: TO ADD
- Repo: https://github.com/thExplorers42/waterline
