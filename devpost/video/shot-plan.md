---
status: draft v2 shot plan (provocation and cold open). In-points are TBD until the final segments land.
film: 147 s (2:27) · 1920×1080 · 30 fps · 4410 frames
companion: story-brief.md (six answers, beats), upload.md (title, description, chapters)
---

# Shot plan: Where the Water Reaches

Built with the **product-teaser-video** skill in Remotion and rendered with `burst run`. The picture follows the voice: lock the VO take first (one continuous ElevenLabs take, split per line), regenerate `timing.ts` from its `placement.json`, then snap the cuts and the music hits to it. The times below are the target placement. A shift of ±0.5 s after the real take is expected.

## 1. Sources

| ID | File (in `evidence/winning-pass/recording/final/`) | Used for | Budget used of 18 s |
|---|---|---|---|
| H1 | `seg-home-01-tabletop.mp4` | S02–S04: tabletop A → B → A, then pinch **See it in my room** and the fold | ~17 s (tight; hold the tabletop if short) |
| H2 | `seg-home-02-rise.mp4` | S05–S07: shelf grows in, water spreads and rises to 20 cm, items "under water" | 18 s + 3 s freeze-hold |
| H3 | `seg-home-03-lift.mp4` | S08–S09: four lifts, Ready 1/4–4/4, "All dry at 20 cm" | 18 s |
| H4 | `seg-home-04-sampleB.mp4` | S10–S12: Try sample B, the rise, "flooded", "Low cubes flooded" | ~16 s + 5 s freeze-hold |
| H5 | `seg-home-05-finale.mp4` | S13–S14: items to the top cubes, bells and sweep, "Drill complete" | 18 s + 1 s hold |
| H6 | `seg-home-06-back.mp4` | S20: **Back to street**, the tabletop returns | 7 s |
| T1 | `seg-street-01-enter.mp4` | S15: **Walk my street**, the panel appears | 7 s |
| T2 | `seg-street-02-layers.mp4` | S16–S17: Heat, then Air and Flood | 13 s |
| T3 | `seg-street-03-pins.mp4` | S18: pins, Share, "3 reports ready · simulated, not sent" | 8 s |
| D1 | `evidence/visual-upgrade/before/5-room-sample-b-flooded.png` → `after/5-room-sample-b-flooded.png` | S19 before/after wipe | stills |
| D2 | `prototype/tools/build_room_props.py` (excerpt around `lift_albedo` / `finish_materials`, lines TBD) and `prototype/tools/build_street.py` | S19 code tile, set as real text in mono (not a screenshot) | text |
| D3 | `evidence/winning-pass/leaf-final/summary.txt` (9 lines, all `succeeded`) | S19 LEAF tile | text |

**Check each segment on arrival:** its real length and fps (earlier takes were VFR, so conform to 30 fps CFR first), whether it has a Lens audio track, whether any panel chrome or foreign window shows, and which items end up in the bottom-row (42 cm) cubes at sample A. The twist needs at least one item to flood at 55 cm. Fill in each `in` below and in `timing.ts`.

**Holds and trims:** freeze-holds on finished states (with a 1.00→1.04 push) are used instead of speed-ups. If a lift or finale only fits with a retime, keep it within ×1.0–×1.5, log it, and add it to the upload disclosures.

## 2. Layouts (portrait 1392×2240 footage in a 16:9 frame)

The footage is portrait (aspect 0.621). It is never stretched or cropped edge to edge. Every shot shows the whole Preview frame. A magnified callout is added beside it, never instead of it.

| Layout | Footage placement | Rest of the frame | Used in |
|---|---|---|---|
| **L1 Data split** | Scaled ×0.446 to **621×1000**, at x 1199–1820, y 40–1040. Rounded 18 px corners, 1 px `#5FE3FF` stroke at 30%, soft shadow. | Left column x 120–1080 holds the type cards. Background `#071219` with faint grain and a very slow caustic-light drift (a CSS gradient driven by frame, not footage). | Cold open, sample B, street, close |
| **L2 Hero centre** | Scaled ×0.482 to **671×1080**, centred (x 624–1295). | Behind it, the **same clip** scaled to cover 1920×1080, blurred 48 px, brightness −35%, saturation +10%: the water's own light fills the frame. The left gutter (624 px) takes the big counters; the right gutter takes the ruler. | Shelf reveal, rise, lift, finale |
| **L3 Focus callout** | L1 panel, plus an inset card of a source crop at ×1.3 max (e.g. the "flooded" label or the "Low cubes flooded" hint). The inset is 520×420 px with a 2 px leader line to the source area. | Left column keeps one number. | S11 |
| **L4 Process** | Three tiles, 520×760 each, 60 px gaps, centred: (a) before/after wipe, (b) code, (c) LEAF log. Stills fit inside the tile, letterboxed on `#0D1C26`. | Slug row above the tiles. | S19 |
| **END** | none | Title lockup on `#071219` | S21 |

**Slug (all footage shots):** a thin mono line above the panel, 26 px, white at 70%: `LENS STUDIO PREVIEW · SPECS 27 · EVENING ROOM` (or `· EVENING OUTDOOR`). It names where the footage is from, like a documentary location slug. It isn't a disclaimer sentence.

**Transitions:** hard cuts inside a scene. The panel stays fixed and only the clip cuts, so the frame feels like one continuous monitor. L1↔L2 is a 12-frame move of the panel (scale and x, spring, no overshoot). Fade through black (0.4 s) at Home → Street (1:36.6–1:37.4) and Street → Process (2:04.8–2:05.2).

## 3. Type system

- **Numerals:** Archivo ExtraCondensed Black (Google Fonts, OFL), 240–300 px, tabular figures. Unit ("cm", "°C") at 40% size, baseline-aligned.
- **Labels:** JetBrains Mono Medium, caps, 30 px, tracking +6%.
- **Lines and title:** Atkinson Hyperlegible Bold, the Lens's own font (OFL), so the film's text matches the in-scene labels.
- **Colours:** water `#5FE3FF` (matches the Lens's waterline), risk amber `#FFB347` ("under water" / "flooded"), dry green `#8CF5A8` ("dry"), paper white `#F2F7F9`, background `#071219`. Contrast ≥ 4.5:1 throughout.
- **Data tag:** every sample number carries a small outlined mono pill, `SAMPLE`, as part of its label (the format calls for labelled sample data, and it matches the Lens). Real geometry (shelf rows) carries `SHELF ROW` instead. There is no other fine print.
- **Motion:** numbers count up frame-driven (`interpolate`, ease-out cubic, 18–24 frames). Cards enter with a 6-frame y-slide and opacity and leave with a 6-frame fade. Hold ≥ 0.6 s per big word.
- **Captions:** not burned in (the frame is already type-led). Ship `captions.srt` from `lines.json` for YouTube CC. A `burnCaptions` prop exists if the coordinator wants them burned in (24 px from the bottom, L1 left column only).

### Type cards

| ID | Content | Colour | Shot |
|---|---|---|---|
| C1 | **55 cm** (counts 0→55) · `SAMPLE B · FLOOD DEPTH` | amber | S02 |
| C2 | **20 cm** under a shrunk **55 cm** · `SAMPLE A` / `SAMPLE B` | cyan / amber | S03 |
| C3 | Title **Where the Water Reaches** (Atkinson Bold 88 px, left gutter, 2 lines) | white | S05 |
| C4 | Ruler, right gutter: 0–120 cm scale, ticks at `42` `80` `116` (`SHELF ROW`), a cyan level marker that rises 0→**20 cm** in sync with the Lens water | cyan | S06–S09 |
| C5 | Counter **0/4 → 4/4** · `ITEMS DRY` (amber to green; each step on the Lens's confirm frame) | amber→green | S07–S09 |
| C6 | **55 cm** returns (C1 callback, slams in over 4 frames) · `SAMPLE B` | amber | S10 |
| C7 | Bar compare: `SHELF ROW` **42 cm** (white bar) vs `SAMPLE B` **55 cm** (amber bar, grows past it) | white / amber | S11 |
| C8 | Line, left column, 2 rows: *Fifty-five isn't a number.* / *It's your bottom shelf.* (Atkinson Bold 64 px, row 2 in amber) | white / amber | S12 |
| C9 | **4/4** · `UPPER CUBES · DRY` | green | S14 |
| C10 | **44°C** `OPEN PAVING · SAMPLE` over **34°C** `SHADE · SAMPLE` | amber / cyan | S16 |
| C11 | **AQI 160** `SAMPLE` then **35 cm** `SAMPLE FLOOD DEPTH` | white / cyan | S17 |
| C12 | **3** `REPORTS READY` (each pin increments it, matching the Lens) | white | S18 |
| C13 | Tile captions: `BEFORE` / `AFTER` · `BLENDER BUILD SCRIPT` · **9/9** `LEAF RUNS PASSED` | white / green | S19 |
| C14 | **55 cm** a last time, with a small 42/80/116 shelf glyph and a green tick on the top row | amber→white | S20 |
| C15 | End card: **Where the Water Reaches** / `A LENS FOR SPECS · BUILT IN LENS STUDIO` | white / cyan | S21 |

## 4. Shot list

Times are film seconds. **In** is the source in-point in seconds (TBD = find the anchor event named). VO lines are numbered as in §5.

| Shot | Film | Beat | Layout | Source · in (anchor) | Picture | Type | VO | Music / SFX |
|---|---|---|---|---|---|---|---|---|
| S01 | 0.0–1.0 | Cold open | black | none | Black. | none | none | Drone fades in from −∞ (M1) |
| S02 | 1.0–7.0 | Provocation | L1 | H1 · TBD (0.5 s before the **Show sample B** pinch) | Tabletop street; pinch B; the flood extent spreads across the model. In-scene: "Fictional street · Simulated flood extent". | C1 counts with the spread | V01 @1.4, V02 @3.4 | Lens hover, click; drone |
| S03 | 7.0–12.0 | Provocation | L1 | H1 · continues | Hold B, then **Show sample A**: the extent shrinks back. | C2 | V03 @7.4 | Drone; a 2 s low swell under "Hard, isn't it?" |
| S04 | 12.0–18.0 | Failure | L1 | H1 · TBD (1 s before the **See it in my room** pinch) | Pinch; the street folds away. | C2 fades out at 13.0 | V04 @12.3 | Pulse enters at 14.0 (M2) |
| S05 | 18.0–24.0 | Reveal | L1→L2 (12 f) | H2 · TBD (the first frame of the shelf growing in) | The shelf grows in with a soft overshoot; water starts spreading from the user. | C3 title 18.5–23.5 | none | water_rise (Lens); M2 swell |
| S06 | 24.0–32.0 | Real scale | L2 | H2 · continues | Water rises to 20 cm, with caustics and a glowing waterline; "Look down · rising to 20 cm". | C4 ruler rises to 20 | V05 @24.4 | rain bed (Lens), pulse |
| S07 | 32.0–39.0 | Stakes | L2 | H2 · last ~4 s, then a 3 s freeze-hold | Four items on the floor, each "under water". | C5 at 0/4 (amber) | V06 @32.4 | rain bed |
| S08 | 39.0–51.0 | The drill | L2 | H3 · TBD (0.5 s before the first grab) | Documents, First aid, Photos and Power strip lifted into cubes; each turns "dry"; Ready 1/4…4/4. | C5 steps on each confirm | V07 @39.4, then silence | grab, place, confirm ×4 (Lens), pulse at half level |
| S09 | 51.0–57.0 | False calm | L2 | H3 · last 6 s | Hold "All dry at 20 cm / Now try sample B". | C5 4/4 green | V08 @52.0 | Warm pad (M3); ready (Lens) |
| S10 | 57.0–65.0 | Twist | L2→L1 (12 f at 57.8) | H4 · TBD (0.3 s before the **Try sample B · 55 cm** pinch) | Pinch; the water climbs past the low cubes. | C6 slams at 58.0 | V09 @58.0 | **0.8 s hard silence 57.0–57.8**, then water_rise and the tense swell (M4) |
| S11 | 65.0–73.0 | Twist lands | L3 | H4 · continues | Labels flip to "flooded"; the hint "Low cubes flooded / Move items higher". Inset: ×1.3 on the flooded item label. | C7 | V10 @65.3 | flooded (Lens); M4 peak at 66.0 |
| S12 | 73.0–78.0 | The insight line | L1 | H4 · freeze-hold on "Low cubes flooded" (1.00→1.04 push) | Held frame. | C8 | V11 @73.4 | M4 drops to a single low note; no kicks |
| S13 | 78.0–90.0 | Payoff | L2 | H5 · TBD (0.5 s before the first item is moved up) | Items moved to the top cubes; "dry"; finale: items pop, a light sweep, four rising bells. | C5 back to 4/4 at the last confirm | none | **Lens bells carry it**; M5 resolves to a major pad under them, music −6 dB |
| S14 | 90.0–97.0 | Relief | L2 | H5 · last ~6 s + 1 s hold | Hold "Drill complete / Only the upper cubes stay dry". | C9 | V12 @90.6 | M5 pad; rain bed fades; fade to black 96.6 |
| S15 | 97.0–104.0 | Expansion | L1 | T1 · TBD (1 s before the **Walk my street** pinch) | Evening plaza; the panel "On my street · sample data" appears on the left. | none (the slug changes to EVENING OUTDOOR) | V13 @97.8 | Fade in from black; lighter pulse (M6) |
| S16 | 104.0–111.0 | Heat | L1 | T2 · TBD (Heat toggle) | The translucent tint; "Open paving 44°C", "Shade 34°C", "Sample surface temp · fictional". | C10 | V14 @104.4 | hover (Lens); M6 |
| S17 | 111.0–117.0 | Air + Flood | L1 | T2 · TBD (Air toggle), Flood in the same take | Drifting haze "Sample AQI 160"; then depth posts "Sample flood depth 35 cm". | C11 (AQI 111.0–114.0, 35 cm 114.0–117.0) | V15 @111.4 | M6 |
| S18 | 117.0–125.0 | Citizens | L1 | T3 · TBD (the first pin choice) | "standing water" pin, "no shade" pin, **Share to city map** → "3 reports ready · simulated, not sent". | C12 | V16 @118.0 | confirm ×n (Lens); fade to black 124.8 |
| S19 | 125.0–134.0 | Design process | L4 | D1, D2, D3 | 125.2–128.5: before→after wipe on the sample-B shelf (primitive frame → wood shelf, real props, caustic water). 128.5–131.2: code tile, the Blender script scrolling slowly (frame-driven). 131.2–134.0: LEAF log lines tick in, then **9/9**. Each tile lights in turn, and the others dim to 40%. | C13 | V17 @125.4 | M6 thins to the pad |
| S20 | 134.0–141.0 | Resolution | L1 | H6 · TBD (0.5 s before the **Back to street** pinch) | The tabletop returns at sample A. | C14 | V18 @135.4 | Pad swells softly; no hit on the line |
| S21 | 141.0–147.0 | End card | END | none | Lockup, 0.6 s fade-in; holds; music tail. | C15 | none | M7 tail at −22 LUFS, last-1 s fade |

## 5. VO script

Direction for the take: a documentary narrator, low-to-mid, measured, restrained, neutral English. Reading data aloud and letting it land, with no alarm and no sales tone. `||` is a pause of about 0.8 s, `|` about 0.4 s. ElevenLabs `eleven_multilingual_v2`, stability 0.5, similarity 0.8, style 0.2, speed 0.9 (0.85 on V01, V11 and V18), fixed seed. Record one continuous take with `<break>` tags and split it with `vo_take_split.py`. Fallback: Foundry `gpt-4o-mini-tts` with the same direction.

| # | Film start | Line (as spoken) | Words | Est. s |
|---|---|---|---|---|
| V01 | 1.4 | Fifty-five centimetres. | 2 | 1.5 |
| V02 | 3.4 | On a flood map, that's a colour on a street. | 10 | 3.0 |
| V03 | 7.4 | Now point to it on your wall. \|\| Hard, isn't it? | 10 | 3.8 |
| V04 | 12.3 | A number on a map doesn't tell you what to move. \| So bring the water home. | 16 | 5.2 |
| V05 | 24.4 | Real scale. \| A real-size shelf. \| Sample A rises to twenty centimetres. | 11 | 5.6 |
| V06 | 32.4 | Documents. First aid. Photos. A power strip. \| All below the line. | 11 | 5.2 |
| V07 | 39.4 | Lift each one above it. | 5 | 1.8 |
| V08 | 52.0 | Everything's dry. \|\| It feels done. | 5 | 2.8 |
| V09 | 58.0 | Then, sample B. \| Fifty-five centimetres. | 5 | 2.8 |
| V10 | 65.3 | It clears the bottom row. \| The cubes that felt safe are flooded. | 12 | 4.4 |
| V11 | 73.4 | Fifty-five isn't a number. \|\| It's your bottom shelf. | 8 | 3.8 |
| V12 | 90.6 | Now you know where the water reaches. \| And what goes up top. | 12 | 4.2 |
| V13 | 97.8 | Outside, the same idea. \| The risks you can't see, drawn where you stand. | 13 | 4.8 |
| V14 | 104.4 | Heat. \| Open paving at forty-four degrees. \| Shade at thirty-four. | 9 | 4.6 |
| V15 | 111.4 | Air quality, as haze. \| Flood depth, at the kerb. | 9 | 3.8 |
| V16 | 118.0 | And neighbours pin what they notice, ready to share with the city. | 12 | 4.2 |
| V17 | 125.4 | Built in Lens Studio with CLAD agents. \| Props from Blender scripts. \| Tested end to end with LEAF. | 17 | 6.6 |
| V18 | 135.4 | Fifty-five centimetres. \|\| Now you can point to it. | 8 | 3.8 |
| | | **Total** | **175** | **≈72 s** |

That's about 2.4 words/s inside the lines (pauses included) and 49% of the film voiced. Silent stretches for the Lens's own sound: 41–52 s (the lifts), 78–90 s (the finale), and 141–147 s (the end card).

**Truth check:** every line matches the Lens. "Ready to share with the city" matches the on-screen "3 reports ready", and the Lens itself shows "simulated, not sent"; the VO never claims anything was sent. "It clears the bottom row" needs H3 to show items placed in the 42 cm row at sample A (check on arrival). If the take differs, change V10 to "The low cubes flood."

**Pronunciation:** "CLAD" as one word (klad). "LEAF" as the word. "SPECS" as the word. "kerb" is the British spelling and sounds the same as "curb".

## 6. Music and sound cues

Ambient synth, generated with ElevenLabs `el_audio.py` (music) or CLAD /build-music. The key is D minor → F major at the payoff, around 72 bpm (25 frames per beat at 30 fps). Snap the card slams to beats.

| Cue | Film | Content | Level |
|---|---|---|---|
| M1 | 0.0–14.0 | A low drone (D, sub plus a filtered saw) with a faint high shimmer; a low swell at 9.5 s | Bed −24 LUFS, ducked −10 dB under VO |
| M2 | 14.0–39.0 | A filtered pulse at 72 bpm, opening slowly as the water rises; a swell into the reveal at 18 s | Duck −9 dB under VO |
| M3 | 51.0–57.0 | False calm: a warm Fmaj7 pad, the pulse drops out | Soft |
| — | 57.0–57.8 | **Hard silence** (music and Lens audio both muted) | — |
| M4 | 57.8–78.0 | Tension: the pulse returns doubled, a rising detuned swell peaking at 66.0, then cut to one low D under V11 | No kicks near V09 or V11 |
| M5 | 78.0–97.0 | Resolution: a major pad tuned to sit under the Lens's finale bells (bells on top, music −6 dB), then sustain under V12; fade to black at 96.6 | Bells are the peak of the mix |
| M6 | 97.0–134.0 | The street: a lighter, airy arpeggio at the same tempo, thinning to the pad by S19 | Duck −9 dB |
| M7 | 134.0–147.0 | A pad swell under V18 (no hit on the line), then a tail under the end card fading in the last 1 s | End card about −22 LUFS |

**Lens audio:** use each take's own track at 0.9 (grab, place, confirm, flooded, water_rise, rain bed, finale bells). If a segment has no audio, lay the matching WAVs from `Where the Water Reaches/Assets/GeneratedSFX/` on the visible event frames.

**Mix targets:** −14 LUFS integrated, true peak ≤ −1 dBTP, VO lines within 2 LU of each other. One mixed WAV at the film level (`mix_audio.py`), not audio per shot.

## 7. Remotion build notes

- Composition `WaterReaches`, 1920×1080, 30 fps, `durationInFrames = 4410`; assert ≤ 5400 (3:00) in `Root.tsx`.
- `src/timing.ts` holds every shot's start, end, source, in-point and card cue in seconds, generated from the VO `placement.json` plus this table. Picture reads only from it.
- Footage: `<OffthreadVideo muted src=… startFrom={in*30}>` inside a `<PortraitPanel layout="L1|L2|L3">` component that owns the scale, position, rounded mask, stroke and blurred-fill backdrop. Freeze-holds use `<Freeze frame=…>` plus a scale interpolate of 1.00→1.04.
- Conform the sources first, on burst: `ffmpeg -i seg.mp4 -r 30 -vsync cfr -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -ar 48000` (keep the audio for the mix).
- Cards are components (`NumberCard`, `CompareBars`, `Ruler`, `Counter`, `LineCard`, `ProcessTiles`, `EndCard`) driven by `useCurrentFrame`, so nothing freezes mid-tick.
- Props: `title`, `burnCaptions` (default false), `slugs` (default true).
- Render on burst, one job at a time, `--concurrency=2`: a 720p preview with a contact sheet first, then 1080p `--crf=18`. Run `qc_teaser.py` (loudness, black/freeze, whisper per line on the final mix) before showing it.
- Keep every cut as `where-the-water-reaches_v<N>-<label>.mp4`; never overwrite. Thumbnail: a frame from S06 (the glowing waterline beside the shelf, with the ruler card) or S02 (the "55 cm" card beside the flooding tabletop). Don't use any S10–S12 frame, because the flooded low cubes give the twist away.
