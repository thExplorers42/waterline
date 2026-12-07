# Credits: Where the Water Reaches

All entries were added on 2026-12-07. The Poly Haven authors come from `https://api.polyhaven.com/assets` (queried 2026-12-07). Poly Haven assets are CC0 1.0: https://polyhaven.com/license. Script paths are relative to the worktree root.

## 3D models

| Asset | Source | Author | Licence | Generator (licence) | Date | Script |
|---|---|---|---|---|---|---|
| Shelf unit (Wooden Display Shelves 01) | https://polyhaven.com/a/wooden_display_shelves_01 | James Ray Cock | CC0 1.0 | none | 2026-12-07 | `prototype/tools/build_room_props.py` (brightened albedo, re-oriented), then CLAD `normalize_glb.js` / `analyze_glb.js` |
| Documents box (Cardboard Box 01) | https://polyhaven.com/a/cardboard_box_01 | Rahul Chaudhary | CC0 1.0 | none | 2026-12-07 | same |
| First aid tin (Medical Box) | https://polyhaven.com/a/medical_box | Ulan Cabanilla | CC0 1.0 | none | 2026-12-07 | same |
| Photos frame (Standing Picture Frame 02) | https://polyhaven.com/a/standing_picture_frame_02 | James Ray Cock | CC0 1.0 | none | 2026-12-07 | same |
| Power strip | Generated for this project (Poly Haven has none). Prompt: `prototype/tools/freegen/out/power_strip.prompt.txt` | the team (generated) | Our output. Concept image generated on our Azure AI Foundry account (FLUX.2-pro) and used only as the TRELLIS input; the image itself is not shipped in the Lens | Concept image: FLUX.2-pro on Azure AI Foundry. Mesh: TRELLIS (MIT) via the Hugging Face Space `trellis-community/TRELLIS`. Cleanup: Blender | 2026-12-07 | `prototype/tools/freegen/trellis_one.py`, then `prototype/tools/build_room_props.py` (slab removal, PBR), then CLAD `normalize_glb.js` / `analyze_glb.js` |
| Tabletop street | Modelled for this project | the team (script) | Ours | Blender (GPL; output is ours), with a Cycles light and AO bake | 2026-12-07 | `prototype/tools/build_street.py` |
| Drill station, water surface and contact rings | Modelled for this project | the team (script) | Ours | none | 2026-12-07 | `prototype/make_room.py` |

## Textures (used in the street model)

| Texture | Source | Author | Licence | Date | Script |
|---|---|---|---|---|---|
| Red Brick 03 | https://polyhaven.com/a/red_brick_03 | Rob Tuytel | CC0 1.0 | 2026-12-07 | `prototype/tools/build_street.py` |
| Painted Plaster Wall | https://polyhaven.com/a/painted_plaster_wall | Amal Kumar | CC0 1.0 | 2026-12-07 | same |
| Asphalt 02 | https://polyhaven.com/a/asphalt_02 | Rob Tuytel | CC0 1.0 | 2026-12-07 | same |
| Rectangular Paving | https://polyhaven.com/a/rectangular_paving | Dimitrios Savva | CC0 1.0 | 2026-12-07 | same |
| Clay Roof Tiles | https://polyhaven.com/a/clay_roof_tiles | Amal Kumar | CC0 1.0 | 2026-12-07 | same |
| Leafy Grass | https://polyhaven.com/a/leafy_grass | Charlotte Baglioni | CC0 1.0 | 2026-12-07 | same |
| Concrete Floor 02 | https://polyhaven.com/a/concrete_floor_02 | Rob Tuytel | CC0 1.0 | 2026-12-07 | same |
| Wood Planks | https://polyhaven.com/a/wood_planks | Amal Kumar | CC0 1.0 | 2026-12-07 | same |

## Shader, sound and font

| Asset | Source | Author | Licence | Generator (licence) | Date | Script |
|---|---|---|---|---|---|---|
| Water shader (`Assets/Water/codeNode.graphShader`) | Written for this project, following the CLAD shader-graph skill | the team | Ours | Lens Studio shader graph | 2026-12-07 | Authored in Lens Studio through MCP |
| Sounds: water_rise, rain_bed, hover, grab, place, confirm, flooded, ready, finale | Synthesized offline | the team | Ours | CLAD build-sfx engine (ls-clad 1.1.0, Snap's Lens Studio agent plugin; the plugin package ships no separate licence file, and only our synthesized output is shipped) | 2026-12-07 | `prototype/make_sfx.js` |
| Atkinson Hyperlegible (Regular, Bold) | https://github.com/google/fonts/tree/main/ofl/atkinsonhyperlegible (google/fonts repository) | Braille Institute of America | SIL OFL 1.1 (`prototype/fonts/OFL.txt`) | none | 2026-12-07 | none |

## Lens Studio and packages (standard tools)

| Item | Notes |
|---|---|
| Lens Studio 5.25.1, SPECS 27 | Snap |
| Interaction Kit 4.0.0, UIKit 4.0.0, LEAF 4.0.0 | Snap packages, from the Lens Studio Asset Library |
| CLAD plugin `ls-clad` 1.1.0 | Snap; the skills and tools were used as documented |
| Preview scenes: Evening Room and Evening Outdoor | Built into Lens Studio. Used for preview only; not part of the Lens |
| `Assets/Render/Echopark.hdr` | Lens Studio default project template asset (`ProjectTemplates/Default/Assets/Echopark.hdr` in the Lens Studio app bundle) |

## Film (devpost/video/final.mp4)

| Item | Source | Notes |
|---|---|---|
| Opening family stills (3) | Generated for this film with FLUX.2-pro on our Azure AI Foundry account | A fictional family, not real people or stock footage. Disclosed in devpost/video/upload.md |
| Narration | ElevenLabs `eleven_multilingual_v2`, stock voice "Daniel" | AI voice. Disclosed in upload.md |
| Lens footage | Lens Studio 5.25.1 Preview, window-only capture (`evidence/winning-pass/recording/final/`) | Preview, not device |
| Flood statistic | Rentschler, Salhab & Jafino, *Nature Communications* 2022 (1.81 billion people exposed to 1-in-100-year floods) | Links in upload.md |
| Fonts | Zilla Slab, Atkinson Hyperlegible (OFL, Google Fonts) | |
