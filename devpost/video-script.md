---
status: final script v1 (narration generated; footage not yet recorded)
length: 2:15 (129 s of picture + 6 s end card)
---

# Video script: Where the Water Reaches (2:15)

**Product line:** See the invisible: climate risk made visible where you stand.

Written with the story-first-demo-film method. The film has two parts: **Home** (the hero, 0:00–1:13) and **Street** (1:13–1:56), then a short close and the end card.

All footage is window-only Lens Studio Preview recordings saved to `evidence/winning-pass/recording/seg-home-*.mp4` and `seg-street-*.mp4`. The edit is in [edit-list.md](edit-list.md), and the narration is in [narration/](narration/) (`lines.json` holds every line's text, duration and placement).

## Story brief

1. **Whose moment?** Someone at home in the evening, a ground-floor resident, looking at two flood numbers that mean nothing to them yet. The speaker is a fictional user of the Lens. They are not the author, and the film gives them no backstory.
2. **Why do today's options fail them?** Flood risk arrives as a number and a colour on a map. Neither shows that the documents, first aid tin and power strip are below the line right now.
3. **The insight:** a number only matters at the height where you stand. The line a viewer repeats is **"See the invisible."**
4. **What makes it real?** The Lens running live, with its own sounds: water rise, rain bed, grab, confirm, flooded and the finale bells. Its real on-screen state: "under water", then "dry", "Ready 4/4", "Low cubes flooded". Every stand-in is labeled in the scene.
5. **The one strong example, start to finish:** the home drill.
   - At 20 cm, lift four items above the line.
   - The twist: sample B at 55 cm floods the low cubes.
   - Move everything to the top. The finale plays: items pop, a light sweep, "Drill complete".
6. **How does the person end?** They know which shelf stays dry. Line: *"Now I know where the water reaches. And what goes on the top shelf."*

**Choices**
- **Hook:** the lived moment. The tabletop street is on screen from frame one, with no title card first. The title fades in over the live picture at 0:09.5.
- **Register:** calm, close and quietly serious. No music by default. The Lens's rain bed and water sounds are the bed, and the finale bells are the peak.
- **Voice:** one synthesized voice, Azure AI Foundry `gpt-4o-mini-tts`, voice `sage`. The direction was "calm, warm, clear, mid-depth, thinking aloud at home, unhurried, no sales tone". It's disclosed in the upload text, not in the film.
- **Narration share:** 94 s of 135 s. The voice stays out during the lift (0:35–0:45) and the finale (0:56–1:06), so the Lens's sounds carry those beats.
- **Twist placement:** sample B lands at 0:45–0:56, in the middle of the home part. The title and the first lines say only "two sample levels", so nothing gives the twist away.
- **Tech beat:** one line near the end (C1), because the Technical score asks for it.

## Honesty in frame

- The Lens's own labels stay in view: "Simulated water · not a forecast", "floor (assumed)", "On my street · sample data", "Sample surface temp · fictional", "Sample AQI 160 · fictional", "Sample flood depth 35 cm" and "simulated, not sent".
- The edit adds a small corner tag as a safety net:
  - "Simulated water · not a forecast" from 0:00 to 1:13.
  - "Fictional sample data" from 1:13 to 1:56.
  - Use `--no-tags` to drop them if the in-scene labels are always readable.
- The voiceover calls every stand-in fictional, sample or simulated: lines 01, 03, 06, 10, 11 and 14.
- No forecast, health or clinical claims. "Shade stays cooler" describes the sample tint, not a measurement.

## Shot list

Times are film times. **VO** is the spoken line, with its start shown as `@m:ss.s` (from `narration/lines.json`). **Caption** is the subtitle: at most 32 characters per row and 2 rows, centred at the bottom. **In-scene** is text the Lens itself shows.

### Part 1: Home (0:00–1:13), Evening Room

| # | Time | Beat | Picture | VO (line, start) | Caption | Sound |
|---|---|---|---|---|---|---|
| H1 | 0:00–0:09 | Moment | Tabletop street on the low table. Pinch **Show sample B**: the flood extent spreads across the model ("Sample B · 55 cm deep"). Pinch **Show sample A**: it shrinks back. Finish on A. In-scene: "Fictional street · Simulated flood extent". | 01 @0:00.3 "This is a fictional street, with two sample flood levels. Twenty centimetres. And fifty-five." | A fictional street. / Sample levels: 20 cm and 55 cm | Hover, click |
| H2 | 0:09–0:15 | Failure | Pinch **See it in my room**. The street folds away and the cube shelf grows in (easeOutBack). **Title fades in at 0:09.5–0:14.5** (top). | 02 @0:09.2 "On a map, those are just numbers. So I bring the water home." | On a map, just numbers. / So I bring the water home. | Click, rain bed starts |
| H3 | 0:15–0:22 | **Hero** | Water spreads across the floor from the user and rises to 20 cm at real scale beside the shelf (rows at 42 / 80 / 116 cm). The glowing waterline. In-scene: "Simulated water · not a forecast", "floor (assumed)", "Look down · rising to 20 cm". | 03 @0:15.5 "Simulated water, at real scale, around the shelf in my room." | Simulated water, real scale, / around the shelf in my room. | water_rise |
| H4 | 0:22–0:30 | Insight | Hold. Four items on the floor: Documents, First aid, Photos, Power strip, each reading "under water". "Ready: 0/4". | 04 @0:22.0 "At twenty centimetres, my documents, first aid, photos and power strip are all below the line." | At 20 cm, all four things / sit below the line. | Rain bed |
| H5 | 0:30–0:42 | The verb | Grab **Documents** and lift it into a cube above the line: "dry", "Ready 1/4". Then **First aid**, **Photos** and **Power strip**: "Ready 4/4". | 05 @0:30.2 "So I lift them, one at a time." *(then silence)* | So I lift them, one at a time. | grab, place, confirm ×4 |
| H6 | 0:42–0:45 | Breath | Hold the hint "All dry at 20 cm / Now try sample B". | none | none | ready |
| H7 | 0:45–0:51 | **Twist** | Pinch **Try sample B · 55 cm**. The water climbs past the low cubes. In-scene: "Rising · …". | 06 @0:45.3 "Now the second sample. Fifty-five centimetres." | Now the second sample: 55 cm. | water_rise |
| H8 | 0:51–0:56 | Twist lands | Items in the low cubes flip to "flooded". The hint reads **"Low cubes flooded / Move items higher"**. | 07 @0:51.6 "The low shelf isn't safe any more." | The low shelf isn't safe / any more. | flooded |
| H9 | 0:56–1:06 | Payoff | Move each item to the top row. Finale: the items pop one by one with a light sweep across the shelf and four rising bells. | none (let the bells play) | none | confirm, finale bells |
| H10 | 1:06–1:13 | Resolution | Hold "Drill complete / Only the upper cubes stay dry" and "Ready: 4/4 · all above the line". Fade out 0.4 s. | 08 @1:06.4 "Now I know where the water reaches. And what goes on the top shelf." | Now I know where the water / reaches. And what goes on top. | Rain bed tails |

### Part 2: Street (1:13–1:56), Evening Outdoor plaza

| # | Time | Beat | Picture | VO (line, start) | Caption | Sound |
|---|---|---|---|---|---|---|
| S1 | 1:13–1:21 | Expansion | Fade in. The plaza at dusk. Pinch **Walk my street**, and the panel "On my street · sample data" appears to the left, leaving the plaza ahead clear. | 09 @1:13.6 "Outside, the same idea. Risks you can't see, drawn where you stand." | Outside, risks you can't see, / drawn where you stand. | hover |
| S2 | 1:21–1:29 | Heat | Toggle **Heat**: a ground temperature tint 6 m around the user, cooler under the shade spots. In-scene: "Sample surface temp · fictional", "Open paving · 44°C", "Shade · 34°C". | 10 @1:21.3 "Heat, from sample temperatures. The shade stays cooler than open paving." | Heat, from sample temperatures. / Shade stays cooler. | hover |
| S3 | 1:29–1:35 | Air | Toggle **Air**: a slow particle haze. In-scene: "Sample AQI 160 · fictional". | 11 @1:29.5 "Air, as a haze from a sample air quality reading." | Air: a haze from a sample / air quality reading. | hover |
| S4 | 1:35–1:40 | Flood | Toggle **Flood**: depth posts with a cyan band and a faint water sheet. In-scene: "Sample flood depth 35 cm". | 12 @1:35.4 "And flood depth, marked at the kerb." | And flood depth, at the kerb. | hover |
| S5 | 1:40–1:48 | Citizens | Choose **Pin: standing water** and pinch the ground: a blue pin drops. Choose **Pin: no shade** and pinch: an orange pin drops. | 13 @1:40.6 "Neighbours can pin what they notice. Standing water. No shade." | Neighbours pin what they see: / standing water, no shade. | confirm ×2 |
| S6 | 1:48–1:56 | Share | Pinch **Share to city map**. The card reads "2 reports ready / simulated, not sent". Fade out 0.4 s. | 14 @1:48.4 "Then share it to a city map. Here, that part is simulated." | Share to a city map. / Here, that part is simulated. | confirm |

### Close (1:56–2:15)

| # | Time | Beat | Picture | VO (line, start) | Caption | Sound |
|---|---|---|---|---|---|---|
| C1 | 1:56–2:04 | Made with | Fade in to the Evening Room. Pinch **Back to street**, and the tabletop returns. (Alternative: the LEAF panel showing `room_drill_full_loop` passed, recorded window-only and cropped to the panel.) | 15 @1:56.4 "Built in Lens Studio with CLAD agents, and tested end to end with LEAF." | Built in Lens Studio with CLAD, / tested end to end with LEAF. | Quiet |
| C2 | 2:04–2:09 | Line | Hold on the tabletop street as the camera eases back. Fade out 0.5 s. | 16 @2:03.9 "See the invisible. Then move what matters." | See the invisible. / Then move what matters. | Rain bed out |
| END | 2:09–2:15 | End card | A dark card (#0b1a24) with "Where the Water Reaches", the line "See the invisible: / climate risk made visible where you stand", and the footer "A Lens for Snap Spectacles · built in Lens Studio" and "Recorded in Lens Studio Preview · all data is fictional sample data". | none | none | Silence |

**Narration:** 16 lines, 94.2 s in total (about 240 words). All 16 were transcribed back with `gpt-4o-transcribe-diarize`, and every one matched its script. "CLAD" came back as "CLADE", which is close to how it's said.

## Capture checklist (record on purpose, window-only)

Record the Preview panel **window only**, landscape and close to 16:9 if you can. Portrait windows also work, because the edit fits them over a blurred fill, but the bottom captions then sit over the lower part of the picture. Scrub every frame for notifications or other windows. Keep the Lens audio on.

| File | Scene | Covers | Notes |
|---|---|---|---|
| `seg-home-01-tabletop.mp4` | Evening Room | H1–H4 | Start on the tabletop at sample A. Toggle B, then back to A. Pinch "See it in my room", let the water rise to 20 cm, and hold about 10 s on the items "under water". "See it in my room" uses the selected sample (`RoomDrill.ts` `enterRoom`), so the sample must be **A** when you pinch it. |
| `seg-home-02-lift.mp4` | Evening Room | H5–H6 | Lift all four items into the middle cubes cleanly, then hold "All dry at 20 cm". You need about 12 s of usable lifting; trim or retime to fit, and disclose any speed-up. |
| `seg-home-03-sampleB.mp4` | Evening Room | H7–H10 | "Try sample B": the rise, "Low cubes flooded", moving the items to the top row, the full finale, then hold "Drill complete" for at least 8 s. |
| `seg-home-04-back.mp4` | Evening Room | C1–C2 | "Back to street", the tabletop returning, then a slow camera ease back. |
| `seg-street-01-enter.mp4` | Evening Outdoor | S1 | "Walk my street" and the panel appearing. |
| `seg-street-02-layers.mp4` | Evening Outdoor | S2–S4 | Heat on (hold about 8 s, then look across the shade spots), then Air (about 6 s), then Flood (about 5 s). Each label must be readable. |
| `seg-street-03-pins.mp4` | Evening Outdoor | S5–S6 | Two pins, one of each type, then Share and hold the card for about 6 s. |

## Disclosures (upload description and AUDIT.md; not spoken)

- Recorded in Lens Studio Interactive Preview. The room and plaza are Lens Studio's **simulated preview scenes**, not a real home or street. The Lens hasn't been tested on SPECS hardware yet.
- All flood, heat, air and report values are fictional sample data. Nothing is a forecast, and "Share to city map" sends nothing.
- The floor height in Preview is assumed (150 cm below the eyes).
- The mouse stands in for the hand pinch.
- **Voice:** synthesized with Azure AI Foundry `gpt-4o-mini-tts` (voice "sage").
- Speed-ups and joined takes: list them from `render.py`'s WARN output after the cut.
- AI coding assistants wrote code under the team's direction. One prop (the power strip) was AI-generated (FLUX.2-pro → TRELLIS). See the README and CREDITS.

## Stranger test (fill in after the cut)

- Can you feel the problem within about 10 s?
- Is there one line you'd repeat ("See the invisible")?
- Is one example seen through to its payoff?
- Is the twist (sample B floods the low shelf) still a surprise?
- So far no human has listened to the narration or watched a cut. Only the machine transcription check has been done.
