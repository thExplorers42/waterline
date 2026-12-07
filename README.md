# Waterline

**See the flood before it finds you.**

[![Waterline: sample B at 55 cm floods the low cubes of a real-size shelf in Lens Studio Preview](evidence/visual-upgrade/after/5-room-sample-b-flooded.png)](evidence/visual-upgrade/after/5-room-sample-b-flooded.png)

**Mission:** make the invisible threats around us impossible to ignore, with every citizen a sensor.

A flood map says "55 cm", and nobody pictures it. Waterline raises simulated water in your own room to that line, at real scale, so you lift what matters above it before it's real.

**Watch the film:** TO ADD (YouTube link after upload) · Repo: [github.com/thExplorers42/waterline](https://github.com/thExplorers42/waterline) · Project folder: `Where the Water Reaches/`

Planned with plan-lens, built by CLAD through the Lens Studio MCP, tested with LEAF: plan-lens → [devpost/design-brief.md](devpost/design-brief.md) → CLAD via the Lens Studio MCP → LEAF.

`Lens Studio 5.25.1` · `SPECS 27 Interactive Preview` · `LEAF 9/9 pass (3 scenarios × 3 runs)` · `Preview only, not tested on device`

[For judges](#for-judges) · [What it does](#what-it-does) · [Gallery](#gallery) · [Run it](#run-it) · [How we built it](#how-we-built-it-with-clad) · [Done criteria](#done-criteria) · [Real vs simulated](#real-vs-simulated) · [Credits](#credits)

Team: Saurabh Gupta, Shiwani Mishra

> Status: submission build for the Learn AR with SPECS hackathon. Verified in Lens Studio 5.25.1 Preview (SPECS 27); not tested on device. All flood, heat and air values are fictional sample data.

## For judges

| You want to… | Where to look |
|---|---|
| **Run it** | [Run it](#run-it): Lens Studio 5.25.1, open `Where the Water Reaches/Where the Water Reaches.esproj`, Preview on **SPECS 27** + **Interactive Preview**, scene **Evening Room** (home) or **Evening Outdoor** (street). The mouse is your hand. |
| **See the key moment** | "See it in my room" → water rises to the sample line beside a 156 cm shelf → lift four items above it. [Gallery](#gallery) shots 3–7. |
| **Design** (complete product) | [What it does](#what-it-does): hub → room drill → sample B → finale → street layer, with reset and recovery from a missed drop. |
| **Technical** (CLAD, Lens Studio, MCP) | [How we built it](#how-we-built-it-with-clad): MCP tools and CLAD skills actually used; [Done criteria](#done-criteria) mapped to LEAF. |
| **Innovation** | Real scale is the message: "55 cm" becomes a line against your own furniture, not a colour on a map. |
| **Evidence** | LEAF 9/9: [evidence/winning-pass/leaf-final/summary.txt](evidence/winning-pass/leaf-final/summary.txt) · criterion map: [evidence/winning-pass/verification.md](evidence/winning-pass/verification.md) · screenshots: [evidence/visual-upgrade/after/](evidence/visual-upgrade/after/) |
| **What's not real** | [Real vs simulated](#real-vs-simulated): fictional sample data, simulated sharing, Preview only (not tested on device), assumed floor. |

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
6. **Street layer: "Walk my street"** (best seen in the Evening Outdoor preview scene). A side panel with toggles over the ground where you stand:
   - **Heat:** a translucent surface-temperature tint from sample values ("Open paving · 44°C", "Shade · 34°C"), labeled "Sample surface temp · fictional".
   - **Air:** soft drifting haze whose density comes from a sample AQI ("Sample AQI 160 · fictional").
   - **Flood:** depth posts with a band at "Sample flood depth 35 cm" and a faint water sheet.
   - **Reports:** pick "standing water" or "no shade", pinch the ground to drop a numbered pin, then **Share to city map**, which shows "3 reports ready · simulated, not sent".

## Gallery

All shots are straight from Lens Studio Preview (SPECS 27, Interactive Preview). In story order:

| | |
|---|---|
| ![](evidence/visual-upgrade/after/1-tabletop.png) | **1.** A tabletop model of a fictional street shows sample A, 20 cm deep, and offers "See it in my room" or "Walk my street". |
| ![](evidence/visual-upgrade/after/2-tabletop-side.png) | **2.** From the side, the 9,289-triangle street model shows sample A water across the market side while the library block stays dry. |
| ![](evidence/visual-upgrade/after/3-room-rising-eye-level.png) | **3.** In the room, a 156 cm cube shelf stands beside a depth gauge, under the header "Fictional sample A · 20 cm" and "Ready: 0/4 above the line". |
| ![](evidence/visual-upgrade/after/4-room-sample-a-start.png) | **4.** Water rises to fictional sample A (20 cm) and the four items on the floor read "under water". |
| ![](evidence/visual-upgrade/after/4b-room-sample-a-all-dry.png) | **4b.** Lifted into cubes above the line, every item turns "dry" and the counter reads Ready 4/4. |
| ![](evidence/visual-upgrade/after/5-room-sample-b-flooded.png) | **5.** Sample B rises to 55 cm: the power strip in a low cube floods and the first aid tin is still under water. |
| ![](evidence/visual-upgrade/after/6-room-sample-b-complete.png) | **6.** Moved higher, all four items are dry again at 55 cm. |
| ![](evidence/visual-upgrade/after/7-room-complete-header.png) | **7.** "Drill complete · Only the upper cubes stay dry", with Try sample A, Reset drill and Back to street. |
| ![](evidence/visual-upgrade/after/8-street-heat.png) | **8.** Outside, "Walk my street" tints open paving warmer and shade cooler from fictional sample surface temperatures. |
| ![](evidence/visual-upgrade/after/9-street-all-layers.png) | **9.** With all layers on, a sample flood-depth post (35 cm) stands in the plaza and the panel offers report pins and a simulated "Share to city map". |

## Demo

- Film: TO ADD (YouTube link after upload)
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
   - `street_layers_full_loop`

   Final sign-off: all three passed three times in a row (9/9). The room drill runs 53–59 s per run, the street loop 18–22 s and the comparison 14–19 s. See [evidence/winning-pass/leaf-final/](evidence/winning-pass/leaf-final/).

The packages are already in the project: Interaction Kit 4.0.0, UIKit 4.0.0 and LEAF 4.0.0.

The asset sources and build scripts are in [prototype/](prototype/). To rebuild:

| What | Command |
|---|---|
| Street model | `Blender -b --python prototype/tools/build_street.py -- <texture_dir> <out.glb>` |
| Room props | `Blender -b --python prototype/tools/build_room_props.py -- <sources_dir> <out_dir>` |
| Sounds | `node prototype/make_sfx.js` (needs the CLAD plugin cache) |

## How we built it with CLAD

**Pipeline:** plan-lens → [devpost/design-brief.md](devpost/design-brief.md) → CLAD via the Lens Studio MCP → LEAF. The design brief sets the done criteria; coding agents built the Lens in Lens Studio through the **CLAD plugin (ls-clad 1.1.0)** and the **Lens Studio MCP endpoint**; LEAF scenarios check those criteria in Preview. This list covers what was actually used.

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
  - **specs-leaf-write-scenarios** and LEAF: three scenarios (see "Run it"), 9/9 passes. Results are in [evidence/winning-pass/](evidence/winning-pass/).
  - **preview-inspection:** checking the live preview.
  - **lens-evaluation (medium):** attempted twice, not completed. The first run was stopped for a shared-machine recording hold; the second lost its Lens Studio instance mid-capture under heavy machine load (notes in `Where the Water Reaches/eval_frames/20261208T015856-medium/BLOCKED.md`). No score is claimed.
- **Outside CLAD:**
  - Blender build scripts for the street (9,289 triangles) and the room props.
  - FLUX → TRELLIS for one generated prop (see Credits).

## Done criteria

From [devpost/design-brief.md](devpost/design-brief.md); full map in [evidence/winning-pass/verification.md](evidence/winning-pass/verification.md).

| # | Criterion | LEAF scenario | Result |
|---|---|---|---|
| H1–H2 | Street model shows sample A (20 cm); toggle to sample B (55 cm) and back | `compare_fictional_flood_extents` | Pass, 3/3 (14–19 s) |
| H3 | Water spreads and rises to 20 cm with a glowing line, "Simulated water · not a forecast", "floor (assumed)" | `room_drill_full_loop` | Pass, 3/3 |
| H4–H5 | Four items "under water" → "dry" in cubes above the line, Ready 4/4; a missed drop returns the item | `room_drill_full_loop` | Pass, 3/3 |
| H6–H7 | Sample B floods the low cubes; recover to 4/4, finale, Reset drill, Back to street | `room_drill_full_loop` | Pass, 3/3 (53–59 s) |
| S1–S4 | Heat tint, AQI haze, flood depth posts, report pins and simulated share | `street_layers_full_loop` | Pass, 3/3 (18–22 s) |

Sound, the finale sweep and comfort on glasses are checked by eye and ear in Preview, not by LEAF. Nothing was tested on a device.

## Built with

`clad` · `lens-studio` · `lens-studio-mcp` · `specs` · `spectacles-interaction-kit` · `spectacles-ui-kit` · `leaf` · `world-query` · `typescript` · `claude-code` · `blender` · `poly-haven` · `azure-ai-foundry` · `trellis`

## Real vs simulated

| Part | In this build |
|---|---|
| The room | The **simulated Evening Room in Lens Studio Preview**. On glasses it would be your own room (device untested). |
| Floor height | Found with a depth hit-test (`WorldQueryModule`). Preview usually returns no hit, so the floor is **assumed 150 cm below the eyes**, and the tag says "floor (assumed)". |
| Flood levels A 20 cm and B 55 cm | **Fictional samples.** Not a forecast, not real data. |
| The street | **Fictional.** No real place. |
| Heat, AQI and flood markers | **Fictional sample values**, labeled in the scene: "Sample surface temp · fictional", "Sample AQI 160 · fictional", "Sample flood depth 35 cm". |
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
