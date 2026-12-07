# Waterline film: frame check (final.mp4 = v4 render, 2:32, 1920×1080, 30 fps)

Checked on the 4-second contact sheet (`burst-out/v3/contact.png`, 38 frames) plus full-res key frames at 5.5, 20, 30, 36, 47, 55, 62, 69, 85, 93, 100, 107, 115, 121, 127, 133, 137, 142 and 149 s.

| Film | Shot | Source (in) | Check |
|---|---|---|---|
| 0:00–0:01 | black | none | intended (blackdetect 0–1 s only) |
| 0:01–0:18 | tabletop A→B→A, pinch See it in my room | seg-home-01 (1.0) | Lens labels "Sample B · 55 cm deep", "Fictional street · Simulated flood extent"; card 55 cm SAMPLE B, then 20 cm |
| 0:18–0:32 | shelf grows in, water to 20 cm | seg-home-02 (0) | title "Waterline / See the flood before it finds you."; ruler to 20 |
| 0:32–0:39 | floor items under water | seg-home-02 (14) + 3 s hold | Ready 0/4 |
| 0:39–0:45 | first aid lifted into a cube | seg-home-03 (0–6 s only) | Lens "Ready 1/4" matches card 1/4 |
| 0:45–0:51 | false calm at 20 cm | seg-home-04 frame 0, held + push | "Documents dry / Photos dry" |
| 0:51–1:07 | sample B to 55 cm | seg-home-04 (0.4) | Lens "First aid flooded", "Power strip flooded" visible; bars 42 vs 55 |
| 1:07–1:12 | insight line | seg-home-04 frame 16.3, held + push | "Fifty-five isn't a number. / It's your bottom shelf." |
| 1:12–1:30 | items moved up | seg-home-05 (0) | first aid reaches top row |
| 1:30–1:37 | Drill complete | after/7-room-complete-header.png | "Ready: 4/4 above the line · Drill complete · Only the upper cubes stay dry" |
| 1:37–2:05 | street: enter, heat, air, flood post, pin | seg-street-01 (0), -02 (0, 10.5), -03 (1) | Lens "Shade · 34°C", "Sample flood depth 35 cm", "Pinned: standing water" match the cards |
| 2:05–2:19 | Built with CLAD montage | before/after 5-room-sample-b-flooded, build_room_props.py excerpt, leaf-final/summary.txt, README skill list | 9/9 PASS, eight skills |
| 2:19–2:26 | back to the tabletop | seg-home-06 (0) | 55 cm + shelf glyph |
| 2:26–2:32 | end card | none | "Waterline · See the flood before it finds you." |

- Foreign content: none. Every frame is a Lens Studio Preview panel capture or our own graphics; no notifications, menu bar or other windows.
- Not used: seg-drill-0 (static shelf with a LEAF debug strip; its LEAF run reported failed), seg-drill-17 and -34 (never written: "Compilation timed out"), seg-leaf-*, seg-home-07*.
- Audio: −14.6 LUFS integrated, true peak −1.7 dBFS, LRA 4.3 LU. The VO lines never overlap (last line ends 2:24.5). Hard silence 0:51.0–0:51.8 before sample B.
- freezedetect (≥6 s): only 1:30.6–1:36.7, the "Drill complete" still (intended).
