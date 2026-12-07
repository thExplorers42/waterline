# Where the Water Reaches: see the invisible, climate risk made visible where you stand

> Status: draft for the Learn AR with SPECS hackathon. Items marked **TO VERIFY** are still being integrated or checked.

## What it does

A flood map says "55 cm". Most people can't picture that, so they don't prepare for it. This SPECS Lens puts the number in your own room. Simulated water spreads across your floor and rises to a sample level at real scale, with a glowing waterline. You then lift four household items above the line before the water rises again.

All data in the Lens is fictional sample data and is labeled that way in the scene. Nothing is a forecast.

**Who it's for:** residents of flood-prone ground-floor homes, and the community groups, workshops and city teams who run preparedness sessions with them.

### The flow

1. **Hub: the street model.** A tabletop model of a fictional street compares two fictional flood samples: **A (20 cm)** and **B (55 cm)**. One pinch switches between them. The sign reads "Fictional street · Simulated flood extent".
2. **Hero: "See it in my room".** The street folds away and a cube shelf unit grows in. Water spreads across the floor and rises to the sample level. The waterline glows, and the label reads "Simulated water · not a forecast".
3. **The drill.** Four items sit on the floor, each labeled "under water": a Documents box, a First aid tin, a Photos frame and a Power strip. Grab each one and drop it into a cube above the line. Its label changes to "dry", a confirm sound plays, and the counter shows **Ready n/4**. If you miss a cube, the item drops back to the floor and the Lens says so.
4. **Sample B.** At 55 cm the lowest cubes flood ("Low cubes flooded · Move items higher"), so you move items higher.
5. **Finale.** When all four are dry, four rising bells play and a light sweeps across the shelf. You can then **Reset drill**, **Try sample A/B**, or go **Back to street**.
6. **Street layer** (in the Evening Outdoor preview scene; **TO VERIFY**: still being integrated). Toggles over the same space:
   - **Heat:** a surface temperature tint from sample values, with shaded spots shown cooler.
   - **Air:** a haze whose density comes from a sample AQI.
   - **Flood:** depth markers.
   - **Reports:** pinch to drop a citizen report pin, then use **Share to city map (simulated)**.

## Demo

- Video: TO ADD (YouTube link after upload)
- Shot list and voiceover: [devpost/video-script.md](devpost/video-script.md)
- Evidence (screenshots, LEAF logs, criterion map): [evidence/](evidence/)

## Run it

You don't need SPECS glasses.

1. Install **Lens Studio 5.25.1**.
2. Open `Where the Water Reaches/Where the Water Reaches.esproj`.
3. In the Preview panel, choose **SPECS 27** and **Interactive Preview**.
4. Pick the preview scene:
   - **Evening Room** for the home flow (street model, then "See it in my room").
   - **Evening Outdoor** for the street layer.
5. Reset the Lens and use the mouse as your hand. Hover and click to pinch; click and drag to grab.
6. Optional automated check: open the LEAF panel and run, in Preview:
   - `compare_fictional_flood_extents`
   - `room_drill_full_loop`
   - `street_layers_full_loop` (**TO VERIFY**)

The packages are already in the project: Interaction Kit 4.0.0, UIKit 4.0.0 and LEAF 4.0.0.

The asset sources and build scripts are in [prototype/](prototype/). To rebuild:

| What | Command |
|---|---|
| Street model | `Blender -b --python prototype/tools/build_street.py -- <texture_dir> <out.glb>` |
| Room props | `Blender -b --python prototype/tools/build_room_props.py -- <sources_dir> <out_dir>` |
| Sounds | `node prototype/make_sfx.js` (needs the CLAD plugin cache) |

## How we built it with CLAD

The Lens was built in Lens Studio by coding agents working through the **CLAD plugin (ls-clad 1.1.0)** and the **Lens Studio MCP endpoint**. This list covers what was actually used.

- **Lens Studio MCP tools:**
  - `ExecuteEditorCode` and `VirtualScene` for scene construction and wiring.
  - `asset-graphql` for materials and assets.
  - `RecompileTypeScriptTool` after every script change.
  - `PreviewInteractTool` and `MovePreviewCamera` to drive the preview.
  - `CapturePanelScreenshotTool` for evidence screenshots.
  - `QueryRuntimeSceneTool` to check runtime state.
  - The LEAF tools (`run_leaf_scenario` and related) to run tests.
- **CLAD skills followed:** CLAD's skill files (read from the local plugin cache) were followed for each of these:
  - **lens-studio-router** and **scene-construction:** scene setup.
  - **materials** and **shader-graph:** the water is a custom code-node shader graph with animated normals, fresnel, a caustic shimmer, glints and a rim fade.
  - **build-mesh:** every external GLB went through `normalize_glb.js --mark-canonical` and `analyze_glb.js --orient-meta` before import.
  - **build-sfx:** every sound was synthesized offline with CLAD's engine: water rise, rain bed, hover, grab, place, confirm, flooded, ready and finale. See [prototype/make_sfx.js](prototype/make_sfx.js).
  - **specs-leaf-write-scenarios** and LEAF: three scenarios (see "Run it"). Results are in [evidence/winning-pass/](evidence/winning-pass/).
  - **preview-inspection:** checking the live preview.
  - **lens-evaluation:** TO VERIFY.
- **Outside CLAD:**
  - Blender build scripts for the street and the room props.
  - FLUX → TRELLIS for one generated prop (see Credits).

## Real vs simulated

| Part | In this build |
|---|---|
| The room | The **simulated Evening Room in Lens Studio Preview**. On glasses it would be your own room (device untested). |
| Floor height | Found with a depth hit-test (`WorldQueryModule`). Preview usually returns no hit, so the floor is **assumed 150 cm below the eyes**, and the tag says "floor (assumed)". |
| Flood levels A 20 cm and B 55 cm | **Fictional samples.** Not a forecast, not real data. |
| The street | **Fictional.** No real place. |
| Heat, AQI and flood markers | **Fictional sample values**, labeled in the scene (TO VERIFY: exact labels). |
| Citizen report pins | Kept in the session only. **"Share to city map (simulated)"** sends nothing anywhere. |
| Household items | 3D stand-ins for your own belongings. |
| Hand input | The mouse stands in for the pinch in Preview. On device it would use Interaction Kit hand tracking (untested). |

The Lens has no network calls, no camera capture and no personal data.

## Stand-ins

- **Preview room:** Lens Studio's built-in scenes stand in for your home and your street. A custom preview room isn't possible in 5.25.1.
- **Flood and climate data:** fictional samples stand in for a real flood, heat or air-quality feed.
- **City map:** "Share to city map" is simulated, and no service exists behind it.
- **Floor:** the assumed floor height stands in for a real depth hit in Preview.

## Accessibility choices

- **Font:** Atkinson Hyperlegible, a typeface designed for low-vision readers.
- **Short text:** one action per line and about 40 characters or fewer. Hints sit on or near the thing they describe, not on a floating panel.
- **Feedback without haptics:**
  - Every hover, grab, place, flood and success has a sound.
  - Every state is also shown as text on the item ("under water", "dry", "flooded") and in the "Ready n/4" counter, so nothing relies on sound alone.
- **Bright content:** colours are bright and edges glow, because black renders transparent on the additive SPECS display.
- **Controls:** a few large UIKit buttons kept low and in view.
- **Mistakes:** a missed drop says so and returns the item. **Reset drill** always works.
- **Motion:** no flashing. The finale is a slow light sweep.

## AI assistance and pre-existing work

- **AI coding assistants** (Claude, and earlier Codex) wrote the code, scripts and these docs under the team's direction. The team chose the concept, design and flow.
- **Design ideas only** came from the team's earlier Meta VR project notes: the real room as the stage, one clear verb, caption length limits, feedback without haptics, and choreography with a finale. No code or assets from those projects were reused.
- **Asset technique credit:** the asset technique (bevelled Blender build scripts with CC0 PBR textures and a baked light pass, and FLUX → TRELLIS for one hero prop) follows the same notes. The scripts in `prototype/tools/` were written fresh for this project.
- **Pre-existing code:** none.
- **Tools and packages used:** Lens Studio templates and packages (Interaction Kit, UIKit, LEAF) and the CLAD plugin's tooling, as the rules allow.

## Credits

Every asset is listed in [evidence/CREDITS.md](evidence/CREDITS.md), with its source, author, licence, generator and script. In summary:

- **Poly Haven (CC0):** four models and eight textures.
- **One AI-generated prop:** the power strip, made with Azure AI Foundry FLUX.2-pro → TRELLIS (MIT) → Blender.
- **Font:** Atkinson Hyperlegible (SIL OFL 1.1, Braille Institute).
- **Sounds:** synthesized with CLAD's build-sfx engine.

## What we learned

- **Real scale is the message.** "55 cm" on a map means little. The same number at knee height next to a shelf changes what you do. The tabletop model became the hub, and the room became the hero.
- **Additive displays punish dark content.** We lifted every albedo and gave the water a bright rim and glints so it reads as water instead of disappearing.
- **Preview can't find a floor.** The depth hit-test returns nothing there, so we built a labeled fallback instead of hiding the guess.
- **LEAF tests make refactors safe.** We changed the drill loop many times, and the LEAF scenarios told us right away when the flow broke.
- **Honesty is a design element.** Labels like "Simulated water · not a forecast" sit in the scene, next to what they describe.
