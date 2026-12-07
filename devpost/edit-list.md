---
status: v1 edit list. Footage in/out times are TBD until recording; the pipeline was tested end to end on a burst VM with placeholder slates plus two old takes.
---

# Edit decision list: Where the Water Reaches (2:15)

This is the ffmpeg-oriented companion to [video-script.md](video-script.md). The machine-readable source of truth is:

| File | What |
|---|---|
| [edit/edl.json](edit/edl.json) | Shot order, source file, **in/out (TBD)**, slot length, fades, title window, corner tags, mix settings |
| [narration/lines.json](narration/lines.json) | Voiceover text, caption rows, wav file, duration, film start/end |
| [edit/render.py](edit/render.py) | Builds the one-pass ffmpeg filtergraph from those two files and runs it (Python stdlib only) |
| [narration/make_narration.sh](narration/make_narration.sh) | Regenerates any narration line with Foundry TTS and re-checks placement |

To change a cut, edit `edl.json` or `lines.json` and rerun the render. Don't hand-edit `filter.txt`.

## 1. Output spec

- **Video:** 1920×1080, 30 fps CFR, H.264 High, `-preset slow -crf 18 -tune film`, yuv420p, `+faststart`.
- **Audio:** AAC 192 kbps, 48 kHz stereo, loudness-normalised to **−16 LUFS integrated, −1.5 dBTP**.
- **Length:** 135.0 s (129 s of shots plus a 6 s end card).
- **Outputs** (in the render's `--out` folder):
  - `film.mp4`
  - `narration_mix.wav`: a voice-only copy for the speech-to-text check.
  - `captions.srt`: for the YouTube upload.
  - `filter.txt`: the exact graph that was used.
- **Versioning:** render each version to its own folder, then rename to `where-the-water-reaches_v<N>-<label>.mp4`. Never overwrite the previous cut.

## 2. Sources

| Kind | Path | Notes |
|---|---|---|
| Raw takes | `evidence/winning-pass/recording/seg-home-0{1..4}-*.mp4`, `seg-street-0{1..3}-*.mp4` | **To be recorded**, window-only (see the capture checklist in video-script.md). Lens audio on. |
| Narration | `devpost/narration/NN-shot.wav` | 16 files, PCM 16-bit, 24 kHz mono. Resampled to 48 kHz stereo in the graph. |
| Font | `prototype/fonts/AtkinsonHyperlegible-{Regular,Bold}.ttf` | SIL OFL 1.1 |
| Music | none by default | Optional `--music FILE` (licence-clean only), looped, gain 0.16, ducked under VO |

The old takes `seg1.mp4`–`seg6.mp4` in the same folder are 1392×2240 portrait VFR recordings from an earlier pass. They were used only to test the pipeline and don't belong in the cut.

## 3. Shot order and trims

Times are seconds into the raw file. Fill in every **TBD** in `edl.json` after recording.

- If `out − in` differs from the slot, `render.py` retimes the clip to fit: video with `setpts`, audio with `atempo`, within ×0.5–×2.0.
- Any retime prints `WARN … DISCLOSE speed-up`. Copy those lines into the disclosures.

| # | Film in–out | Slot | Source | In | Out | Fade | Content |
|---|---|---|---|---|---|---|---|
| H1 | 0:00.0–0:09.0 | 9 | seg-home-01-tabletop | TBD | TBD | | Tabletop, Show sample B, then Show sample A |
| H2 | 0:09.0–0:15.0 | 6 | seg-home-01-tabletop | TBD | TBD | | See it in my room; fold and grow |
| H3 | 0:15.0–0:22.0 | 7 | seg-home-01-tabletop | TBD | TBD | | Water spreads and rises to 20 cm |
| H4 | 0:22.0–0:30.0 | 8 | seg-home-01-tabletop | TBD | TBD | | Items "under water", Ready 0/4 |
| H5 | 0:30.0–0:42.0 | 12 | seg-home-02-lift | TBD | TBD | | Four lifts, Ready 1..4/4 |
| H6 | 0:42.0–0:45.0 | 3 | seg-home-02-lift | TBD | TBD | | "All dry at 20 cm / Now try sample B" |
| H7 | 0:45.0–0:51.0 | 6 | seg-home-03-sampleB | TBD | TBD | | Try sample B · 55 cm; the rise |
| H8 | 0:51.0–0:56.0 | 5 | seg-home-03-sampleB | TBD | TBD | | "Low cubes flooded / Move items higher" |
| H9 | 0:56.0–1:06.0 | 10 | seg-home-03-sampleB | TBD | TBD | | Items to the top row; finale pops, sweep, bells |
| H10 | 1:06.0–1:13.0 | 7 | seg-home-03-sampleB | TBD | TBD | out 0.4 | "Drill complete", Ready 4/4 |
| S1 | 1:13.0–1:21.0 | 8 | seg-street-01-enter | TBD | TBD | in 0.4 | Walk my street; the panel appears |
| S2 | 1:21.0–1:29.0 | 8 | seg-street-02-layers | TBD | TBD | | Heat on |
| S3 | 1:29.0–1:35.0 | 6 | seg-street-02-layers | TBD | TBD | | Air on |
| S4 | 1:35.0–1:40.0 | 5 | seg-street-02-layers | TBD | TBD | | Flood on |
| S5 | 1:40.0–1:48.0 | 8 | seg-street-03-pins | TBD | TBD | | Two pins |
| S6 | 1:48.0–1:56.0 | 8 | seg-street-03-pins | TBD | TBD | out 0.4 | Share card "simulated, not sent" |
| C1 | 1:56.0–2:04.0 | 8 | seg-home-04-back | TBD | TBD | in 0.4 | Back to street; the tabletop returns |
| C2 | 2:04.0–2:09.0 | 5 | seg-home-04-back | TBD | TBD | out 0.5 | Hold the tabletop, camera eases back |
| END | 2:09.0–2:15.0 | 6 | generated | | | in 0.6 | End card |

All cuts are hard cuts, except the fades through black at the two scene changes (Home → Street, Street → Home). Each clip's audio gets an 80 ms fade-in and a 120 ms fade-out so the cuts don't click.

**Per-clip normalisation** (any window size or aspect ratio):
```
[k:v] fps=30, setpts=(PTS-STARTPTS)/SPEED, split [f][b];
[b] scale=1920:1080:force_original_aspect_ratio=increase, crop=1920:1080, boxblur=30:2, eq=brightness=-0.12 [bb];
[f] scale=1920:1080:force_original_aspect_ratio=decrease [ff];
[bb][ff] overlay=(W-w)/2:(H-h)/2, setsar=1, format=yuv420p, trim=duration=SLOT [vK]
[k:a] aresample=48000, aformat=channel_layouts=stereo, atempo=SPEED, apad, atrim=duration=SLOT,
      afade=t=in:d=0.08, afade=t=out:st=SLOT-0.12:d=0.12 [aK]
```
Each source is opened with input seeking (`-ss IN -t OUT-IN -i file`). The clips join with `concat=n=19:v=1:a=1` (18 shots plus the end card).

## 4. Text overlays (drawtext, Atkinson Hyperlegible)

Every string goes to its own `textfile=`, so apostrophes ("isn't", "can't") need no escaping.

| Layer | Font | Size | Position | Style | When |
|---|---|---|---|---|---|
| Caption, 2 rows | Regular | 46 | centred; rows at y = h−212 and h−150 | white on `black@0.55` box, border 14 | line start + 0.15 s to line end + 0.35 s |
| Caption, 1 row | Regular | 46 | centred, y = h−150 | same | same |
| Title | Bold | 72 | centred, y = 90 | white, 2 px shadow | 9.5–14.5 s, 0.5 s alpha fade in and out |
| Title subline "A Lens for Snap Spectacles" | Regular | 34 | centred, y = 185 | #7fe0ff, shadow | same as title |
| Corner tag "Simulated water · not a forecast" | Regular | 28 | x = 40, y = 40 | white 85% on `#0b1a24@0.6` box | 0–73 s |
| Corner tag "Fictional sample data" | Regular | 28 | x = 40, y = 40 | same | 73–116 s |

The corner tags are a safety net in case the Lens's own labels go out of frame. Drop them with `--no-tags` if every take shows the in-scene labels clearly; the story-first rule prefers no extra fine print.

**Caption timing** (from `lines.json`; each row is ≤ 32 characters):

| Line | Shot | VO start–end | Row 1 | Row 2 |
|---|---|---|---|---|
| 01 | H1 | 0.30–8.90 | A fictional street. | Sample levels: 20 cm and 55 cm |
| 02 | H2 | 9.20–14.70 | On a map, just numbers. | So I bring the water home. |
| 03 | H3 | 15.50–21.80 | Simulated water, real scale, | around the shelf in my room. |
| 04 | H4 | 22.00–29.80 | At 20 cm, all four things | sit below the line. |
| 05 | H5 | 30.20–34.55 | So I lift them, one at a time. | |
| 06 | H7 | 45.30–50.65 | Now the second sample: 55 cm. | |
| 07 | H8 | 51.60–55.05 | The low shelf isn't safe | any more. |
| 08 | H10 | 66.40–72.70 | Now I know where the water | reaches. And what goes on top. |
| 09 | S1 | 73.60–80.75 | Outside, risks you can't see, | drawn where you stand. |
| 10 | S2 | 81.30–88.70 | Heat, from sample temperatures. | Shade stays cooler. |
| 11 | S3 | 89.50–94.45 | Air: a haze from a sample | air quality reading. |
| 12 | S4 | 95.40–98.65 | And flood depth, at the kerb. | |
| 13 | S5 | 100.60–106.50 | Neighbours pin what they see: | standing water, no shade. |
| 14 | S6 | 108.40–114.25 | Share to a city map. | Here, that part is simulated. |
| 15 | C1 | 116.40–123.65 | Built in Lens Studio with CLAD, | tested end to end with LEAF. |
| 16 | C2 | 123.90–128.70 | See the invisible. | Then move what matters. |

Example of one caption row as generated:
```
drawtext=fontfile='fonts/AtkinsonHyperlegible-Regular.ttf':textfile='text/cap07_0.txt':fontsize=46:fontcolor=white:
  box=1:boxcolor=black@0.55:boxborderw=14:x=(w-tw)/2:y=h-212:enable='between(t,51.75,55.40)'
```

**End card** (6 s on `color=0x0b1a24`, 0.6 s fade-in, silent):
- "Where the Water Reaches": Bold 92, white, at y = 30%.
- "See the invisible:" and "climate risk made visible where you stand": Regular 48, #7fe0ff, at y = 30% + 140 and + 205.
- "A Lens for Snap Spectacles · built in Lens Studio": Regular 30, white 75%, at y = 80%.
- "Recorded in Lens Studio Preview · all data is fictional sample data": Regular 26, white 55%, at y = 80% + 48.

## 5. Narration placement

Each wav is delayed to its `film_start_s` and the 16 are summed:
```
[NN:a] aresample=48000, aformat=channel_layouts=stereo, adelay=MS|MS [nK]      (K = 0..15)
[n0]…[n15] amix=inputs=16:normalize=0:dropout_transition=0, apad, atrim=duration=135, asplit=3 [vo1][vo2][vo3]
```
- No two lines overlap; `make_narration.sh` checks this.
- The voice is silent during the lift (34.6–45.3 s), the finale (55.1–66.4 s) and the end card. The Lens's own sounds carry those beats.

## 6. Mix and ducking

```
[acat] volume=0.9 [lens]                                   Lens audio from the takes (rain bed, water, grab, confirm, flooded, bells)
(optional) [music] aresample, atrim=135, volume=0.16, afade in 2 s, afade out 4 s;  [lens][mus] amix=normalize=0 [beds]
[beds][vo1] sidechaincompress=threshold=0.03:ratio=8:attack=20:release=450 [ducked]     beds dip about 8–10 dB under the voice
[ducked][vo2] amix=inputs=2:normalize=0, loudnorm=I=-16:TP=-1.5:LRA=11 [aout]
[vo3] loudnorm=I=-16:TP=-1.5:LRA=11 [voonly]                → narration_mix.wav
```
- Where no VO plays (H5 after 0:34.6, H6, H9, the end of H10), the bells and confirms play at full level. That's the emotional peak.
- If a take has no audio track, `render.py` substitutes silence. Lay in sounds from `Where the Water Reaches/Assets/GeneratedSFX/` (`water_rise`, `rain_bed`, `confirm`, `flooded`, `finale`) as a `--music`-style bed only if the Lens audio didn't record.

## 7. Encode

### Primary: Azure, `burst run` (ffmpeg 6.1 with drawtext on Ubuntu 24.04)

Run from the worktree root after filling in the in/out times:
```bash
burst run -s d16 -t 45 \
  -i devpost/edit -i devpost/narration -i prototype/fonts -i evidence/winning-pass/recording \
  -o evidence/winning-pass/film/v1 \
  -- 'python3 $IN/edit/render.py --recording $IN/recording --narration $IN/narration --fonts $IN/fonts --out $OUT 2>&1 | grep -vE "^\s*(frame|size)=" | tail -20'
```
- **With a music bed:** add `-i path/to/music.wav` and `--music $IN/music.wav`.
- **Placeholder dry run** (before footage exists): add `--placeholder --preview` and use `-s d4 -t 20`.
  - Tested 2026-12-08 on d4: 4 min wall time (mostly VM start), about ₹0.12.
  - Result: 135.0 s, integrated −15.8 LUFS.
- If burst reports **SPEND LOCK**, stop and tell the owner. Never unlock.

### Fallback: on the Mac, only if the job is short

Homebrew's default `ffmpeg` 9.0 here is built **without drawtext** (no libfreetype), and `render.py` will refuse to run with it. You need a full build (for example `brew install ffmpeg-full`) on your PATH first. Then:
```bash
# 1) write filter.txt and print the exact command, without encoding
python3 devpost/edit/render.py --recording evidence/winning-pass/recording --narration devpost/narration \
  --fonts prototype/fonts --out evidence/winning-pass/film/v1 --dry-run
# 2) encode at low priority on 2 threads
nice -n 15 python3 devpost/edit/render.py --recording evidence/winning-pass/recording --narration devpost/narration \
  --fonts prototype/fonts --out evidence/winning-pass/film/v1 --threads 2
```
Step 2 runs this single ffmpeg pass:
```
nice -n 15 ffmpeg -hide_banner -y -threads 2 \
  -ss <in> -t <len> -i evidence/winning-pass/recording/seg-…mp4   (× 18 shots, from edl.json)
  -f lavfi -t 6 -i color=c=0x0b1a24:s=1920x1080:r=30 -f lavfi -t 6 -i anullsrc=r=48000:cl=stereo \
  -i devpost/narration/01-H1.wav … -i devpost/narration/16-C2.wav \
  -/filter_complex evidence/winning-pass/film/v1/filter.txt \
  -map [vout] -map [aout] -c:v libx264 -preset slow -crf 18 -profile:v high -tune film -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -movflags +faststart -t 135 evidence/winning-pass/film/v1/film.mp4 \
  -map [voonly] -c:a pcm_s16le -t 135 evidence/winning-pass/film/v1/narration_mix.wav
```
On ffmpeg 6.x, `-/filter_complex` becomes `-filter_complex_script`; `render.py` picks the right flag automatically.

Per the compute policy, use the fallback only if it finishes in under about 2 minutes (for example with `--preview` checks). The delivery encode goes to burst.

## 8. QC after each render

1. Look at frames across the whole film (for example one every 10 s). Check that no foreign windows or notifications appear, captions don't cover the key in-scene text ("Ready n/4", "Low cubes flooded"), and the labels are readable.
2. Transcribe `narration_mix.wav` with `gpt-4o-transcribe-diarize` and compare it to `lines.json`.
3. Check loudness with `ebur128`: about −16 LUFS integrated, with true peak ≤ −1.5 dBTP.
4. Copy every `WARN … retimed` line into the disclosures in video-script.md and the upload text.
5. Run the stranger test (video-script.md) and note what no human has watched yet.
