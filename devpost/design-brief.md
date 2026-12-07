---
status: draft
---

# Where the Water Reaches

**See the invisible: climate risk made visible where you stand.**

The audience, setting, placement and sample values below are design assumptions (marked **Assumption**). All parts described are integrated and pass LEAF in Preview.

## The one spatial moment

A resident presses **See it in my room**. Water spreads across their own floor and rises to the sample level at real scale. A glowing waterline stops at knee height beside a shelf unit. The four things they'd need after a flood sit on the floor below it. They lift each one above the line.

## Why it belongs on glasses

- **It draws in the world at real size.** "55 cm" becomes a line against the user's own furniture.
- **It leaves the body free.** The user bends, reaches and moves items with their hands.
- **A screen would show a chart. Glasses show the water where it would be.**

## Product or overlay

A self-contained preparedness drill with a street-scale overview. All values are fictional samples, labeled in the scene:
- Flood sample A is 20 cm and sample B is 55 cm.
- Heat, AQI and flood markers on the street use sample values.

No live data, forecasts or warnings.

## Audience (Assumption)

Residents of flood-prone ground-floor homes, and the community groups and city teams who run preparedness sessions with them.

## Where things live

- **Hub (Evening Room preview).** A tabletop model of a fictional street, about 1 m away and a little below eye level.
  - The sign reads "Fictional street · Simulated flood extent".
  - Landmark labels sit on their buildings.
  - A large **See it in my room** button sits at the near edge.
- **Room drill.**
  - **Floor.** Found with a depth hit-test. Preview gives no hit, so the Lens assumes the floor is 150 cm below the eyes (Assumption) and labels it "floor (assumed)".
  - **Water.** Centred on the user and spreading across the floor.
  - **Shelf station.** In front of the user, with tags for the floor and the low, middle and top rows on the shelf itself.
  - **Text.** The notice, title, progress and hint sit above the shelf. Each item carries its own label.
- **Street layer (Evening Outdoor preview).** Layers drawn over the plaza ground. A compact panel sits to the left so the street ahead stays clear; report pins stand where you drop them.

## Hands and input

- Hover and pinch the UIKit buttons:
  - **See it in my room**
  - **Try sample B · 55 cm** / **Try sample A · 20 cm**
  - **Reset drill**
  - **Back to street**
- Grab and drag the items with Interaction Kit manipulation.
- In Interactive Preview, the mouse does the same: click to pinch, drag to grab.

## When things show

1. Start on the street model at sample A.
2. **See it in my room:** the street folds away and the shelf grows in with a soft overshoot. The water rises with a sound and the hint "Look down · rising to 20 cm".
3. Items read "under water" until they rest in a dry cube, then "dry". The counter shows **Ready n/4 above the line**.
4. **Missed drop:** "Missed · <item> is back on the floor".
5. **Sample A complete:** "All dry at 20 cm · Now try sample B".
6. **Sample B:** "Low cubes flooded · Move items higher".
7. **Finale:** four rising bells and a light sweep. "Drill complete · Only the upper cubes stay dry".

## Done criteria

### Home (Evening Room, Interactive Preview)

| # | Criterion | Check |
|---|---|---|
| H1 | After reset, the street model shows the fictional-data notice, both landmark labels, Sample A, the sample toggle and **See it in my room**. | LEAF `compare_fictional_flood_extents` + visual |
| H2 | Toggling sample B and back swaps the extents, the condition label and the button text. | LEAF `compare_fictional_flood_extents` |
| H3 | **See it in my room** shows the shelf station, then water spreads and rises to 20 cm with a glowing waterline. "Simulated water · not a forecast" and "floor (assumed)" are visible. | LEAF `room_drill_full_loop` (state) + visual (look) |
| H4 | All four items start on the floor labeled "under water". Dragging each into a cube above the line makes it "dry" and plays a confirm sound, and the counter reaches **Ready: 4/4**. | LEAF `room_drill_full_loop` |
| H5 | Dropping an item outside a cube returns it to the floor with a "Missed" hint. | LEAF `room_drill_full_loop` + mouse in Preview |
| H6 | **Try sample B · 55 cm** raises the water. Items in the low cubes become "flooded" and the hint says to move them higher. Moving them up reaches 4/4 and plays the finale (bells and sweep). | LEAF `room_drill_full_loop` (state) + visual and audio (finale) |
| H7 | **Reset drill** returns all items to the floor, and **Back to street** restores the street model. | LEAF `room_drill_full_loop` |

### Street layer (Evening Outdoor, Interactive Preview)

| # | Criterion | Check |
|---|---|---|
| S1 | **Heat** tints the ground from sample surface temperatures, shows shaded spots cooler, and is labeled as fictional sample data. | LEAF `street_layers_full_loop` + visual |
| S2 | **Air** shows a haze whose density follows the sample AQI, with a label. | LEAF `street_layers_full_loop` + visual |
| S3 | **Flood** shows depth markers with sample depths. | LEAF `street_layers_full_loop` + visual |
| S4 | A pinch drops a report pin, and pins persist for the session. **Share to city map (simulated)** shows a summary and sends nothing. | LEAF `street_layers_full_loop` |

### Visual or device-only checks

- Text and lines are readable at about 1 m against the evening scenes. Nothing important relies on dark content, and nothing covers the thing being looked at. *Visual, in Preview.*
- Real floor detection, comfort, arm height and tracking. *Device only, untested.*

## Out of scope

- Forecasts, real hazard data, emergency warnings and route advice.
- Any real upload, and any capture or identification of people.

## Risks and open questions

- **Preview floor.** The assumed floor height may not match on device, which needs a device test.
- **Readability.** Water and text contrast in daylight are unchecked, so we use the evening scenes.
- **Report pins.** Real crowdsourced pins would need moderation and privacy design before any real sharing.

## Build notes for CLAD

- Build for SPECS 27 and run in Lens Studio Interactive Preview. Use Interaction Kit and UIKit for input that the mouse and LEAF can drive.
- Every external GLB goes through build-mesh normalize and orient. Sounds come from build-sfx. The water uses a shader-graph code node.
- Keep every simulated label visible. Keep content bright for the additive display.
- Rerun the LEAF scenarios after every change, and save the evidence in `evidence/`.
