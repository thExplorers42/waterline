---
status: draft v2 (provocation and cold open). Replaces the first-person story in devpost/video-script.md.
length target: 2:27 (147 s)
production: product-teaser-video skill (Remotion, 1920×1080, 30 fps), rendered with burst
---

# Story brief: Where the Water Reaches

**What the Lens does (checked against README.md, devpost/design-brief.md and evidence/winning-pass/verification.md):** a SPECS Lens, verified in Lens Studio 5.25.1 Preview. A tabletop model of a fictional street compares two fictional flood samples, A at 20 cm and B at 55 cm. **See it in my room** puts a real-scale cube shelf (rows at 42, 80 and 116 cm) beside you, and simulated water spreads across the floor and rises to the sample level with caustics and a glowing waterline. You lift four floor items (Documents, First aid, Photos, Power strip) into cubes above the line: each turns "dry" with a confirm sound, up to **Ready 4/4**. Sample B at 55 cm floods the low cubes ("Low cubes flooded / Move items higher"). When everything is in the upper cubes, a finale plays (rising bells, a light sweep): "Drill complete / Only the upper cubes stay dry". Outside, **Walk my street** draws sample heat (44°C paving, 34°C shade), air (AQI 160 haze), flood-depth posts (35 cm) and citizen pins on the plaza, and **Share to city map** shows "3 reports ready · simulated, not sent".

All numbers in the film are fictional samples, exactly as the Lens labels them.

## The six answers

1. **Whose moment?** You: a ground-floor resident, at home in the evening, reading a flood figure ("up to 55 cm") that you nod at and can't place. The feeling is a vague unease you can't act on. The film speaks to the viewer in the second person, so the viewer stands in that room.

2. **Why do today's options fail them?** Flood risk arrives as a number and a colour on a map. A number has no height until it's next to your own things, so it doesn't tell you what to move, and most people move nothing.

3. **The one reframing insight:** a flood depth only means something at the height of your own shelf. The line a viewer repeats: **"Fifty-five isn't a number. It's your bottom shelf."**

4. **What makes it real?** The Lens itself, running live in Lens Studio Preview with its own sounds (water rise, rain bed, grab, confirm, flooded, the finale bells) and its own on-screen state ("under water", "dry", "Ready 4/4", "Low cubes flooded"). The real-scale shelf rows (42 / 80 / 116 cm) give the numbers a body. The design-process beat shows real before-and-after screenshots, the Blender build scripts and the real LEAF log (9 of 9 runs passed). There is no outside statistic: every number is the Lens's own sample data, set as bold type cards with the same "sample" label the Lens uses.

5. **The one strong example, start to finish:** the home drill. The water rises to sample A (20 cm); the four items are lifted into cubes; "All dry at 20 cm" feels like the end. **Twist, middle third (0:57–1:18):** sample B comes back from the cold open, 55 cm clears the bottom row at 42 cm, and the cubes that felt safe flood. The items go up top, and the finale plays through to "Drill complete". The street layer follows as a short expansion, not a second example.

6. **How does the person end?** Relieved, and able to answer the cold open's question. They know which cubes stay dry. Closing line, over the tabletop returning: **"Fifty-five centimetres. Now you can point to it."**

## Choices (each with its reason)

- **Hook: provocation and a cold open.** Frame one is the Lens already running (the tabletop street flooding to sample B), and a huge "55 cm" counts up beside it. The voice dares the viewer: "Now point to it on your wall. Hard, isn't it?" The film's job is to make that question answerable. The cold open shows the number, not what it does to the shelf, so the twist is held for the middle.
- **Register: data-driven, tense, then relieved.** Cool, controlled, documentary. Tension builds with the water and peaks at sample B. Relief arrives through the Lens's own finale bells, not through the narrator.
- **Music: ambient synth.** A low drone and a filtered pulse (about 72 bpm) under the cold open and the rise. A false-calm warm pad at "All dry at 20 cm". Hard silence for about 0.8 s before sample B, then a tense rising swell. It resolves into a major pad tuned under the finale bells, and stays light and airy on the street. A soft tail under the end card. Source: ElevenLabs `el_audio.py` or CLAD /build-music (cue sheet in shot-plan.md).
- **Voice: a documentary narrator.** Low-to-mid, measured, restrained, neutral English accent, no alarm and no sales tone. It's the voice of someone reading data aloud and letting it land, which suits the bold-numbers format and keeps the tension cool instead of frightened. ElevenLabs, recorded as one continuous take and split per line (product-teaser-video §4); audition 4 voices on V01, V10 and V11. Fallback: Azure AI Foundry `gpt-4o-mini-tts` with the same direction.
- **Narration share:** 18 short lines, 175 words, about 72 s of a 147 s film (about 49%). The voice stays out of the lift (0:41–0:51), the finale (1:18–1:30) and the end card. The Lens's confirm sounds and bells carry those beats.
- **Tech in the story?** Only for a few seconds, as the design-process beat (2:05–2:14): before and after, the Blender scripts and LEAF 9/9, with one line of VO. The full tool list belongs in the description.
- **Nearest reference:** neither reference film is copied. The Aevy short lends the move of starting inside the problem and giving one insight that changes how you see a number. The a16z-style documentary grammar (product-teaser-video §2) lends the long holds on big lines and quick numeric type.
- **Real-world footage:** none. Everything is the Lens in Lens Studio Preview (window-only recordings in `evidence/winning-pass/recording/final/`) plus the design-process material already in `evidence/`.
- **Length: 2:27.** The drill needs its full arc (20 cm, false calm, 55 cm, finale) and the street needs about 30 s to show all four layers. That fits under the 3:00 limit with room to spare.

## Beats

| # | Time | Beat | Line (VO) | Picture | Sound |
|---|---|---|---|---|---|
| 1 | 0:00–0:12 | **Provocation** (the moment) | "Fifty-five centimetres." / "On a flood map, that's a colour on a street." / "Now point to it on your wall. Hard, isn't it?" | The tabletop street floods to sample B, then back to A. The "55 cm" card counts up, then the 20 / 55 pair appears. | Drone in; Lens hover and click |
| 2 | 0:12–0:18 | **Failure** | "A number on a map doesn't tell you what to move. So bring the water home." | Pinch **See it in my room**; the street folds away. | Pulse enters |
| 3 | 0:18–0:39 | **Insight at real scale** | (title, no VO) / "Real scale. A real-size shelf. Sample A rises to twenty centimetres." / "Documents. First aid. Photos. A power strip. All below the line." | The shelf grows in; the water spreads and rises with caustics to a glowing waterline; four items read "under water". Ruler card ticks to 20 cm. | water_rise, rain bed |
| 4 | 0:39–0:57 | **The example: the drill** | "Lift each one above it." (then silence) / "Everything's dry. It feels done." | Four lifts, four "dry" labels, Ready 1/4 to 4/4; hold "All dry at 20 cm / Now try sample B". | grab, place, confirm ×4; warm false-calm pad |
| 5 | 0:57–1:18 | **Twist** | "Then, sample B. Fifty-five centimetres." / "It clears the bottom row. The cubes that felt safe are flooded." / "Fifty-five isn't a number. It's your bottom shelf." | The "55 cm" card returns; the water climbs; labels flip to "flooded"; "Low cubes flooded / Move items higher". Bar compare: bottom row 42 cm vs water 55 cm. | 0.8 s silence, water_rise, flooded, rising swell |
| 6 | 1:18–1:37 | **Payoff and relief** | (no VO through the finale) / "Now you know where the water reaches. And what goes up top." | The items go to the top cubes; finale bells and light sweep; hold "Drill complete / Only the upper cubes stay dry". | finale bells; score resolves to major |
| 7 | 1:37–2:05 | **Expansion: the street** | "Outside, the same idea. The risks you can't see, drawn where you stand." / "Heat. Open paving at forty-four degrees. Shade at thirty-four." / "Air quality, as haze. Flood depth, at the kerb." / "And neighbours pin what they notice, ready to share with the city." | Evening plaza: Walk my street, Heat, Air, Flood, two pin types, Share → "3 reports ready · simulated, not sent". Numeric cards 44°C / 34°C, AQI 160, 35 cm, 3 reports. | Lighter pulse, hovers, confirms |
| 8 | 2:05–2:14 | **Design process** | "Built in Lens Studio with CLAD agents. Props from Blender scripts. Tested end to end with LEAF." | Before → after wipe of the shelf; the Blender build script; the LEAF log and "9/9 PASS". | Pulse thins |
| 9 | 2:14–2:27 | **Resolution and close** | "Fifty-five centimetres. Now you can point to it." | **Back to street**: the tabletop returns; the 55 cm card, now resolved. End card: Where the Water Reaches · A Lens for SPECS. | Pad tail |

**Where the twist sits:** it lands at 1:05, in the middle of the film (44%). Before it, the cold open plants "55 cm" only as an unplaced number, and 0:51–0:57 sets up false calm. The YouTube title, thumbnail and first line don't mention the bottom shelf.

## Disclosures (upload description and AUDIT.md only, never in the film)

- Recorded in Lens Studio 5.25.1 Interactive Preview (SPECS 27), window-only. The room and plaza are Lens Studio's built-in simulated preview scenes. The Lens hasn't been tested on SPECS hardware.
- All flood, heat, air and report values are fictional sample data. Nothing is a forecast or a real place. "Share to city map" is simulated and sends nothing.
- The floor height in Preview is assumed (150 cm below the eyes). The mouse stands in for the hand pinch.
- Narration is a synthetic (TTS) voice. Music and any added sound design are generated.
- Trims, freeze-holds and any speed-ups or joined takes are listed from the edit log after the cut.
- AI coding assistants wrote code under the team's direction. One prop (the power strip) is AI-generated (FLUX.2-pro → TRELLIS). The other assets are Poly Haven CC0, script-built in Blender, or synthesized with CLAD.

## Stranger test (fill in after the cut)

- Do you feel the problem within about 10 s? (The cold-open dare.)
- Is there one repeatable line? ("Fifty-five isn't a number. It's your bottom shelf.")
- Is one example seen through to its payoff? (20 cm, then 55 cm, then the finale.)
- Is the twist still a surprise when it lands?
- No human has heard the narration or watched a cut yet.
