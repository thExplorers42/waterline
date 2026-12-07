# Criterion map: winning pass (visual upgrade + street layer)

Lens Studio 5.25.1 · SPECS 27 · Interactive Preview · Interaction Kit 4.0.0 · UIKit 4.0.0 · LEAF 4.0.0
Instance verified: 2026-12-08, 00:24–01:00 IST. Home in **Evening Room**; street in **Evening Outdoor**.

**LEAF sign-off:** all three scenarios passed three runs in a row (9/9): `room_drill_full_loop` (53–59 s each), `street_layers_full_loop` (18–22 s), `compare_fictional_flood_extents` (14–19 s). See [leaf-final/summary.txt](leaf-final/summary.txt) and [leaf-final/leaf-log-tail.txt](leaf-final/leaf-log-tail.txt).

| # | Criterion (devpost/design-brief.md) | LEAF | Visual evidence (Preview) | Result |
|---|---|---|---|---|
| H1 | Street model: notice, landmark labels, Sample A, toggle, "See it in my room" | compare_fictional_flood_extents | [1-tabletop](../visual-upgrade/after/1-tabletop.png), [2-tabletop-side](../visual-upgrade/after/2-tabletop-side.png) | Pass |
| H2 | Sample B and back swaps extent, label, button | compare_fictional_flood_extents | (before set: ../sample-b.png) | Pass |
| H3 | Station appears, water spreads and rises to 20 cm, glowing line, "Simulated water · not a forecast", "floor (assumed)" | room_drill_full_loop (state) | [3-room-rising-eye-level](../visual-upgrade/after/3-room-rising-eye-level.png), [4-room-sample-a-start](../visual-upgrade/after/4-room-sample-a-start.png) | Pass |
| H4 | Four items start "under water"; each into a cube above the line → "dry", confirm sound, Ready 4/4 | room_drill_full_loop | [4b-room-sample-a-all-dry](../visual-upgrade/after/4b-room-sample-a-all-dry.png) | Pass (sound: audio check in recording) |
| H5 | Missed drop returns the item with a "Missed" hint | room_drill_full_loop | mouse in Preview (earlier pass) | Pass |
| H6 | Sample B 55 cm: low cubes "flooded", hint to move higher; recover to 4/4, finale | room_drill_full_loop (state, isFinalePlaying) | [5-room-sample-b-flooded](../visual-upgrade/after/5-room-sample-b-flooded.png), [6-room-sample-b-complete](../visual-upgrade/after/6-room-sample-b-complete.png), [7-room-complete-header](../visual-upgrade/after/7-room-complete-header.png) | Pass (bells/sweep: visual + audio) |
| H7 | Reset drill and Back to street | room_drill_full_loop | recording seg-home-06 | Pass |
| S1 | Heat tint, cooler shade, fictional label | street_layers_full_loop | [8-street-heat](../visual-upgrade/after/8-street-heat.png) | Pass |
| S2 | Air haze from sample AQI, labeled | street_layers_full_loop | [9-street-all-layers](../visual-upgrade/after/9-street-all-layers.png) | Pass |
| S3 | Flood depth markers with sample depth | street_layers_full_loop | [9-street-all-layers](../visual-upgrade/after/9-street-all-layers.png) | Pass |
| S4 | Pinch drops pins that persist; Share shows "3 reports ready · simulated, not sent" | street_layers_full_loop (incl. one real pinch on the ground) | recording seg-street-03 | Pass |

**Visual only (checked in Preview):** labels use Atkinson Hyperlegible, white or tinted on dark evening scenes; the street panel sits left of centre so the plaza ahead stays clear; heat tint is translucent (≈30% alpha) so the real paving reads through.

**Device only (untested):** real floor detection (Preview assumes the floor 150 cm below the eyes), arm height and comfort, hand-tracking reach, spatial audio on glasses.

**Known limits seen in Preview:** at 2.3 m the 1.56 m shelf, the floor items and the header don't all fit the Preview field of view at once, so the user (and the video) looks down to the items and up to the header. Preview's synthetic hand sometimes can't reach an item at the very bottom of the view until the camera looks at it; the mouse and LEAF are unaffected.
