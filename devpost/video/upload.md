---
status: final cut v3 (devpost/video/final.mp4, 2:48; papercraft cards, family opening). v1 kept as final_v1.mp4 (2:32). Don't upload: the coordinator uploads after Saurabh approves.
---

# YouTube upload: Waterline

## Title

Waterline — See the flood before it finds you

## Description

The water came in at night. The documents were on the bottom shelf.

About 1.8 billion people live where a 1-in-100-year flood would reach them. A flood map gives them a colour and a number. Waterline shows them the line, in their own room.

Our mission: make the invisible threats around us impossible to ignore, with every citizen a sensor. This Lens is a first, real step toward it, shown honestly in Lens Studio Preview.

Waterline is a Lens for SPECS (project folder: "Where the Water Reaches") that turns a flood depth into a line in your own room. Simulated water spreads across the floor and rises to a sample level at real scale, beside a real-size shelf. You lift the things you'd need after a flood (documents, first aid, photos, a power strip) above the line, then try a second, higher sample and see which cubes stay dry. Outside, "Walk my street" draws sample heat, air quality and flood depth on the ground where you stand, and lets neighbours pin what they notice.

Built for the Learn AR with SPECS hackathon.
Code and write-up: TBD (repo / Devpost link)

**Source for the number**
- 1.81 billion people (23% of the world's population) are directly exposed to flood depths over 0.15 m in a 1-in-100-year flood. Rentschler, J., Salhab, M. and Jafino, B. A. (2022), "Flood exposure and poverty in 188 countries", *Nature Communications* 13, 3527. https://www.nature.com/articles/s41467-022-30727-4 . World Bank summary: "Flood risk already affects 1.81 billion people", https://blogs.worldbank.org/en/climatechange/flood-risk-already-affects-181-billion-people-climate-change-and-unplanned . (The film rounds this to "about 1.8 billion" in the voice and shows "1.81 billion" on screen. The earlier 2020 World Bank working paper by Rentschler and Salhab, "People in Harm's Way", gave 1.47 billion with older data; we cite the 2022 peer-reviewed figure.)

**What you're seeing, and what's simulated**
- Everything was recorded in **Lens Studio 5.25.1 Interactive Preview (SPECS 27)**, window-only. The room and the plaza are Lens Studio's built-in simulated preview scenes ("Evening Room" and "Evening Outdoor"), not a real home or street. The Lens hasn't been tested on SPECS hardware yet.
- **All numbers are fictional sample data:** flood samples A (20 cm) and B (55 cm), the street's 35 cm flood depth, the 44°C / 34°C surface temperatures and AQI 160. None of it is a forecast, a warning or a real place. The Lens labels each of these as sample data in the scene, and the film's number cards are labelled "sample" to match.
- **Sharing is simulated.** "Share to city map" shows "3 reports ready · simulated, not sent" and sends nothing anywhere. There is no city map service behind it.
- In Preview, the floor height is assumed (150 cm below the eyes), and the mouse stands in for the hand pinch.
- **The opening family (0:00–0:15) is AI-generated imagery, not real people or a real flood:** three photoreal stills of one fictional family made with FLUX.2-pro (Black Forest Labs, on Azure AI Foundry), animated with a slow push-in and grain. The voice-over describes an illustrative moment, not a real case.
- **The vision section (2:01–2:25) is vision, not a shipped feature.** City-wide risk layers and citizens as sensors are where this could go; the Lens today shows sample street layers and in-session pins only. The strip under it reuses our own Preview street frames.
- **Editing:** No footage was sped up or slowed down. Clips were trimmed and joined from separate Preview takes. Three finished states are held as still frames: the items "under water" at 20 cm (0:42–0:46), the false-calm "dry" state at sample A (0:52–0:58, a slow push-in), and sample B over the low cubes (1:14–1:19, a slow push-in). "Drill complete" (1:34–1:41) is a Lens Studio Preview screenshot from the same build, not video. The street's air-quality and kerb flood-depth shots from v1 were cut for length. The process montage (2:25–2:37) shows real artifacts: the done criteria from devpost/design-brief.md, before/after screenshots from evidence/visual-upgrade, an excerpt of prototype/tools/build_street.py, the LEAF final summary (9/9) and the CLAD skills list from the README.
- **Sound:** the Preview recordings had no usable audio, so the Lens's own sound files (water rise, rain bed, hover, grab, place, confirm, flooded, ready, finale) were laid in during the edit, timed to the on-screen events.

**AI tools and generated assets**
- **Opening images are AI-generated** (FLUX.2-pro): the family at their door, the mother at the bottom shelf, the family on the stairs.
- **Narration is an AI voice:** ElevenLabs text-to-speech (eleven_multilingual_v2, stock voice "Daniel"). The v1 lines were one take split per line; the new opening, turn and vision lines were generated per line in the same voice and settings and level-matched.
- **Music** is AI-generated: ElevenLabs Music (instrumental ambient synth bed). The Lens's own sounds (water, confirms, bells) were synthesized with CLAD's build-sfx engine.
- **Code:** AI coding assistants (Claude, earlier Codex) wrote the Lens code, the build scripts and the docs under the team's direction, working in Lens Studio through Snap's CLAD plugin (ls-clad 1.1.0) and the Lens Studio MCP. The team chose the concept, design and flow.
- **One 3D prop is AI-generated:** the power strip (a FLUX.2-pro concept image on Azure AI Foundry → TRELLIS mesh → Blender cleanup). The other props and textures are Poly Haven CC0 assets, prepared by our own Blender build scripts. The tabletop street was built from a Blender script.
- **Testing:** three LEAF scenarios passed three runs in a row (9/9) in Preview.
- The film was composited with a Python (Pillow) + ffmpeg script and rendered on an Azure VM.

**Credits**
- 3D models and textures: Poly Haven (CC0). Full list with authors in evidence/CREDITS.md (TBD link).
- Film type: Zilla Slab (Mozilla), Atkinson Hyperlegible (Braille Institute), JetBrains Mono and Bebas Neue, all SIL OFL 1.1. Card look after the papercraft exhibit in Saurabh's Skills Atlas (paper sheet, engraved hatching, torn die-cut cards).
- Built with Lens Studio, Interaction Kit, UIKit and LEAF (Snap).

## Chapters

```
0:00 The water came in at night
0:15 Bring the water home
0:46 The drill
0:58 The second sample
1:34 Drill complete
1:41 Walk my street
2:01 The mission
2:25 How we made it
2:37 Point to it
```

Checked against final.mp4 (2:48). Each chapter is ≥ 10 s.

## Captions

Upload `devpost/video/captions.srt` (21 cues, timed to the v2 mix) as English closed captions.

## Thumbnail

`devpost/video/thumbnail.png` (1920×1080): the family on the stairs (AI-generated still) with the torn paper "1.81 billion" card. Frame at 0:12 of final.mp4.
