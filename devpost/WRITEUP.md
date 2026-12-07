# Waterline

**See the flood before it finds you.**

*A SPECS Lens, built and tested in Lens Studio 5.25.1 Preview (project folder: Where the Water Reaches). Not tested on device.*

**Film:** TO ADD · **Repo:** [github.com/thExplorers42/waterline](https://github.com/thExplorers42/waterline)

Team: Saurabh Gupta, Shiwani Mishra

## For judges

| You want to… | Where to look |
|---|---|
| **Run it** | Lens Studio 5.25.1 → open `Where the Water Reaches/Where the Water Reaches.esproj` → Preview: **SPECS 27**, **Interactive Preview**, scene **Evening Room** (home) or **Evening Outdoor** (street). The mouse is your hand. Steps in the repo README, "Run it". |
| **What to look at** | Press "See it in my room": water rises to the sample line beside a 156 cm shelf, and you lift four items above it. Then try sample B (55 cm). Gallery images 3–7. |
| **Design** | "What it does" below: hub → room drill → sample B → finale → street layer, with reset and missed-drop recovery. |
| **Technical** | "How we built it": plan-lens → `devpost/design-brief.md` → CLAD via the Lens Studio MCP → LEAF, with LEAF 9/9. |
| **Evidence** | Repo `evidence/winning-pass/leaf-final/summary.txt` (LEAF runs), `evidence/winning-pass/verification.md` (criterion map), `evidence/visual-upgrade/after/` (Preview screenshots). |
| **What's not real** | Fictional sample data, simulated sharing, Preview only (not tested on device), assumed floor. See the box at the end. |

## Inspiration

Our mission: **make the invisible threats around us impossible to ignore, with every citizen a sensor.**

We don't see flood depth, heat islands or dirty air. Usually they reach us as a colour on a map, or a number in a spreadsheet.

A flood map might say "55 cm". That number is accurate, but nobody feels it. You don't picture it against your own sofa. So the papers stay in the bottom drawer and the power strip stays on the floor.

Glasses can draw at real size, right where the thing would happen. We wanted to make invisible risks hard to ignore, by turning that number into a line on your own wall.

## What it does

It's a short flood drill for your home, plus a street view of three climate layers. **All the data in it is fictional sample data**, and the Lens labels it that way, right next to what it describes. Nothing is a forecast.

**1. The street model.** A tabletop model of a fictional street compares two sample floods: **sample A (20 cm)** and **sample B (55 cm)**. One pinch switches between them. The sign reads "Fictional street · Simulated flood extent".

**2. "See it in my room".** The street folds away and a shelf unit grows in. Water spreads across the floor and rises to the sample level at real scale, with a glowing waterline. The label says "Simulated water · not a forecast".

**3. The drill.** Four things you'd need after a flood sit on the floor, each labeled "under water": a Documents box, a First aid tin, a Photos frame and a Power strip. You grab each one and drop it into a cube above the line. Its label turns to "dry", a confirm sound plays, and the counter climbs to **Ready: 4/4**. If you miss, the Lens says "Missed" and puts the item back on the floor.

**4. Sample B.** At 55 cm the low cubes flood ("Low cubes flooded · Move items higher"), so you move things up again. When all four are dry, four rising bells play and a light sweeps across the shelf. Then you can **Reset drill**, try the other sample, or go **Back to street**.

**5. "Walk my street".** A small panel sits to one side, with layers drawn on the ground around you:
- **Heat:** a see-through temperature tint. "Open paving · 44°C", "Shade · 34°C".
- **Air:** a soft haze set by "Sample AQI 160 · fictional".
- **Flood:** depth posts marked "Sample flood depth 35 cm".
- **Reports:** choose "standing water" or "no shade", then pinch the ground to drop a numbered pin. **Share to city map** shows "3 reports ready · simulated, not sent". It is simulated: nothing leaves the Lens.

It's for people in flood-prone ground-floor homes, and the community groups and city teams who run preparedness sessions with them.

## How we built it

**The pipeline:** plan-lens → `devpost/design-brief.md` → CLAD via the Lens Studio MCP → LEAF. The design brief fixed the done criteria; CLAD built the Lens through the Lens Studio MCP; LEAF scenarios check each criterion in Preview.

We built it in **Lens Studio 5.25.1** for **SPECS 27**, and ran it in **Interactive Preview** using the Evening Room and Evening Outdoor scenes.

**Claude Code** did the building under the team's direction. It drove Lens Studio through the **Lens Studio MCP** and followed the **CLAD** plugin's skills:
- **scene-construction** to build and wire the scene.
- **materials** and **shader-graph** for the water. It's a custom code-node shader with moving ripples, a bright rim, glints and a caustic shimmer.
- **build-mesh**: every outside model was normalized and orientation-checked (`normalize_glb`, `analyze_glb`) before import.
- **build-sfx**: all nine sounds were synthesized offline. These are the water rise, the rain, hover, grab, place, confirm, flooded, ready and the finale.
- **specs-leaf-write-scenarios**: three LEAF test scenarios, all passing 9/9 (three scenarios × three runs).
- **lens-evaluation (medium):** attempted twice, not completed. The first run was stopped for a shared-machine recording hold; the second lost its Lens Studio instance mid-capture under heavy machine load (notes in `Where the Water Reaches/eval_frames/20261208T015856-medium/BLOCKED.md`). No score is claimed.

Input and UI use **Interaction Kit 4.0.0** and **UIKit 4.0.0**. Tests use **LEAF 4.0.0**. The scripts are TypeScript.

The assets:
- **Blender build scripts.** One builds the tabletop street from CC0 textures, with bevels and a baked light pass (9,289 triangles). The other prepares the room props.
- **Poly Haven (CC0)** models and textures: the shelf unit, cardboard box, medical box, picture frame, and eight textures for the street.
- **One generated prop.** Poly Haven had no power strip, so we made one: an image from **FLUX.2-pro** on Azure AI Foundry, turned into a mesh with **TRELLIS**, then cleaned up in Blender.
- **Real sizes.** The shelf is 156 cm tall, with cube rows at 42, 80 and 116 cm. The items are real size too. For example, the Documents box is 31 × 20.5 × 23.2 cm and the Power strip is about 29 × 6 × 15 cm.
- **Atkinson Hyperlegible** (OFL) for every label, a typeface designed for low-vision readers.
- **Narration** for the demo video, from **Azure AI Foundry gpt-4o-mini-tts**.

## Challenges we ran into

**Dark water disappears.** On the SPECS display, black is see-through. Our first water simply vanished. We rebuilt it around light: a bright rim, glints and a glowing waterline. We also brightened every prop.

**No floor in Preview.** The Lens looks for the floor with a depth hit-test. In Preview that never hits, so the Lens assumes the floor is 150 cm below your eyes. It says so on the floor tag: "floor (assumed)". We'd rather show the guess than hide it.

**Making a drill feel like a product.** The first version was a chart with a button. Getting it to feel right took a clear start, one simple action (lift it above the line), a way to recover from a missed drop, a reason to try the second sample, and a finale.

**Fitting it all in view.** At room scale the shelf, the items on the floor and the header text don't all fit in the Preview view at once. You look down at the items and up at the header, much as you would in a real room.

## Gallery captions

All images are straight from Lens Studio Preview (SPECS 27, Interactive Preview), in story order.

1. `1-tabletop.png`: A tabletop model of a fictional street shows sample A, 20 cm deep, and offers "See it in my room" or "Walk my street".
2. `2-tabletop-side.png`: From the side, the 9,289-triangle street model shows sample A water across the market side while the library block stays dry.
3. `3-room-rising-eye-level.png`: In the room, a 156 cm cube shelf stands beside a depth gauge, under the header "Fictional sample A · 20 cm" and "Ready: 0/4 above the line".
4. `4-room-sample-a-start.png`: Water rises to fictional sample A (20 cm) and the four items on the floor read "under water".
5. `4b-room-sample-a-all-dry.png`: Lifted into cubes above the line, every item turns "dry" and the counter reads Ready 4/4.
6. `5-room-sample-b-flooded.png`: Sample B rises to 55 cm: the power strip in a low cube floods and the first aid tin is still under water.
7. `6-room-sample-b-complete.png`: Moved higher, all four items are dry again at 55 cm.
8. `7-room-complete-header.png`: "Drill complete · Only the upper cubes stay dry", with Try sample A, Reset drill and Back to street.
9. `8-street-heat.png`: Outside, "Walk my street" tints open paving warmer and shade cooler from fictional sample surface temperatures.
10. `9-street-all-layers.png`: With all layers on, a sample flood-depth post (35 cm) stands in the plaza and the panel offers report pins and a simulated "Share to city map".

## Accomplishments that we're proud of

- The moment the water reaches the shelf at real scale makes sense in a few seconds, with no explanation.
- The whole loop works end to end in Interactive Preview with a mouse as your hand: the start, the drill, recovering from a miss, sample B, the finale and reset.
- **LEAF tests pass reliably.** We ran all three scenarios three times in a row, and they passed every time (9/9). The room drill test uses real drag interactions and takes 53–59 seconds per run.
- Every stand-in is labeled in the scene, next to the thing it describes.

## What we learned

**Real scale is the message.** "55 cm" on a map is a statistic. The same number at knee height, next to your shelf, is a decision.

**Make it bright.** On an additive display, good visuals come from light and edges, not dark materials.

**Honest labels build trust.** Saying "floor (assumed)" or "simulated, not sent" works better than hiding the guess.

**Tests let you keep changing things.** We reworked the drill many times, and LEAF told us straight away whenever we broke it.

## What's next

- **Test on real SPECS glasses.** We need to check real floor detection, comfort, reach and walking around the shelf. We haven't tested it on a device yet.
- **Real local data.** We'd replace the samples with real flood-depth data, clearly labeled. That needs a data partner and careful wording, so it never reads as a forecast.
- **Real report sharing.** We want groups to share report pins in a real workshop. That needs moderation and privacy design first.
- **More of the home.** More household items and room types, plus cooler and cleaner walking routes on the street layer.

## Built with

clad, lens-studio, lens-studio-mcp, specs, spectacles-interaction-kit, spectacles-ui-kit, leaf, world-query, typescript, claude-code, blender, poly-haven, azure-ai-foundry, flux, trellis, atkinson-hyperlegible

> **What is real vs simulated**
>
> **Real:** the Lens, its interactions and LEAF tests running in Lens Studio Preview (Evening Room and Evening Outdoor). The models, shelf and items are built at real size.
>
> **Simulated:** all flood, heat and air values are fictional sample data (flood samples A 20 cm and B 55 cm). "Share to city map" is simulated and sends nothing. There is no GPS, network or live data.
>
> **Untested:** Preview only; it hasn't run on a SPECS device yet. Preview has no depth hit, so the floor is assumed 150 cm below the eyes and labelled "floor (assumed)".
