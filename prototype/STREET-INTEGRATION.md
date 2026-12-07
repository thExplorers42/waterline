# Street layers: integration notes

Files: `prototype/StreetLayers.ts`, `prototype/StreetLayersScenario.ts` and an updated `prototype/LeafIndex.ts`
(adds `street_layers_full_loop`). Copy them into `Where the Water Reaches/Assets/` next to `RoomDrill.ts`.
`StreetLayers.ts` loads sounds with `requireAsset("./GeneratedSFX/hover.wav")` and `./GeneratedSFX/confirm.wav`,
so it must sit in the same folder as `GeneratedSFX/`, the same as RoomDrill.

These files have **not been compiled**: the offline `tsc` download was blocked. I checked the types by hand against
`Support/StudioLib.d.ts`, `Cache/TypeScript/lib/LensifyTS/Declarations/Decorators.d.ts` and the InteractionKit,
UIKit and Leaf package sources. Run Recompile first and fix anything it reports.

## Scene objects to create (the "Evening Outdoor" scene)

| Object | Where | Notes |
|---|---|---|
| `WalkMyStreet` | child of the tabletop hub (`Flood Tabletop`), placed beside `SeeInRoom` | An empty object. The script adds a UIKit Button (26 × 9 cm, "Walk my street") and its Interactable. Leave its scale at 1, or adjust the position to suit the tabletop's 0.85 scale. |
| `Street Root` | scene top level (not under the tabletop or the camera), **enabled** | An empty object. The script builds everything inside it on start and then disables it. It is moved to the user's feet when they enter, so it must have no scaled parent. |
| `Street Layers Controller` | scene top level | Holds the `StreetLayers` script component. **The name must match exactly**, because the scenario finds the component by this name. |

### StreetLayers inputs

| Input | Wire to |
|---|---|
| `tabletop` | `Flood Tabletop`, the hub. It is hidden while the street is open and shown again on Back. |
| `enterButton` | `WalkMyStreet` |
| `root` | `Street Root` |
| `cameraObject` | the Camera object, the same one RoomDrill uses |
| `unlitMaterial` | a new **Unlit** material (see Assets) |
| `font` | optional. Same font as the rest of the UI, or leave it empty. |

The scenario uses the existing `LeafIndex` component. No other scene changes are needed.

## Assets

- **Unlit material**, for example `Assets/Street/StreetUnlit.mat`. Blend mode **Normal**, **Two Sided** on,
  and **Base Texture enabled**, with any texture assigned. The script clones it for each element and sets
  `mainPass.baseColor`, `mainPass.baseTex`, `twoSided` and `depthWrite = false` on the translucent parts. If
  Base Texture is off, the heat disc shows as a flat warm tint instead of the temperature field.
- Sounds that already exist: `GeneratedSFX/hover.wav` (toggles) and `GeneratedSFX/confirm.wav` (pin drop, share).
- No GLBs. All geometry is built with MeshBuilder at runtime.

## Objects created at runtime (all under `Street Root`)

- `StreetPanel`: 120 cm ahead and 35 cm below the eyes, tilted toward them. It holds `StreetTitle`, the
  toggles `StreetHeat`, `StreetAir` and `StreetFlood`, the pin-type toggles `StreetPinWater` and
  `StreetPinShade`, the buttons `StreetShare` and `StreetBack`, `StreetStatus`, and `StreetShareCard` with
  `StreetShareText`. Every button is 9 cm tall.
- `StreetHeatLayer`: `HeatDisc`, 6 m radius, with a 128² ProceduralTexture field. Labels are `HeatLabel`,
  `ShadeLabel0` to `ShadeLabel2` and `OpenLabel`.
- `StreetAirLayer`: `StreetHaze`, 300 motes as 600 crossed quads in one mesh that slowly rotates and bobs.
  The label is `AirLabel`.
- `StreetFloodLayer`: `FloodPlane`, a faint water sheet that rises to 35 cm, and `FloodPost0` to `FloodPost2`
  with a cyan band at 35 cm and labels `FloodLabel0` to `FloodLabel2`.
- `StreetFloor`: an invisible 12 × 12 m box collider with an Interactable, centred 3 m ahead. A pinch on it
  drops a pin where the ray hit (`interactor.targetHitPosition`). If there is no hit position, the pin lands
  1.5 m ahead.
- `StreetPins/StreetPin<N>`: base, stem, diamond head (blue for standing water, orange for no shade) and `PinLabel`.

All numbers are fictional samples (44 °C / 34 °C, AQI 160, 35 cm), and every on-screen caption says so.
Share only shows "N reports ready / simulated, not sent". Nothing leaves the device.

## Risks and things to check in Preview

1. **Heat texture orientation.** I assumed `setPixels` row 0 is v = 0. If the cool circles don't line up with
   the "Shade · 34°C" labels, set `HEAT_FLIP_V = true`.
2. **Text scale.** World Text sizes copy RoomDrill (130/110 at about 1.5–2 m), and far labels are scaled up
   1.3–1.8×. Check that they are readable at 3–5 m in Preview.
3. **"°" glyph.** If the chosen font has no degree sign, change it to "C" in `buildHeat`.
4. **Floor collider and the hub.** The floor target only exists while `Street Root` is enabled, which is street
   mode only, so it can't steal pinches from the tabletop. Inside street mode, panel buttons are nearer and win
   the raycast.
5. **LEAF trigger on `StreetFloor`.** The scenario's third pin comes from a real trigger on the floor. If the
   LEAF interactor's ray from the hand to the collider centre (0, 0, −300 cm) hits the lower edge of the panel
   instead, the `waitUntil` for 3 pins times out. If that happens, move `FLOOR_TARGET_CENTER_Z` further out.
6. **Floor height** is the assumed 150 cm below the eyes, and is not detected. RoomDrill's `WorldQueryModule`
   hit test could be copied in later.
7. **Room drill.** RoomDrill also hides and restores the same tabletop. Don't enter both at once; each Back
   button restores the tabletop on its own.
