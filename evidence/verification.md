# SPECS preview verification

Lens Studio 5.25.1 · SPECS 27 · Interactive Preview · Evening Room  
Interaction Kit 4.0.0 · UIKit 4.0.0 · LEAF 4.0.0

| Draft criterion | Interactive Preview outcome | LEAF coverage |
| --- | --- | --- |
| 1. Reset shows the notice, both landmarks, Sample A and the comparison control | **Passed.** All five text elements are visible on the starting view. [Sample A](sample-a.png) | **Passed** for text and default extent state. Visual readability checked in Preview. |
| 2. Switch to Sample B and see the library steps reached | **Passed.** The outline reaches the library steps. The near-left condition label reads **Sample B** and the near-right action button reads **Show sample A**. [Sample B](sample-b.png) | **Passed** for the release interaction, both extent states and both strings. Geometric contact checked in Preview. |
| 3. Switch back to Sample A | **Passed.** The original river-side extent, **Sample A**, and **Show sample B** return. [Return to A](sample-a-return.png) | **Passed** for the reverse interaction, both extent states and both strings. |
| 4. Move sideways and operate the same world-relative button | **Passed.** A 10 cm lateral Preview move preserved the landmarks and line relative to the model. The leftmost platform edge clips at this angle. A mouse click on the highlighted button returned the scene to Sample A. [Side before click](side-view.png) · [Side after click](side-view-mouse.png) | No LEAF test. Checked visually and with the Interactive Preview mouse. |

LEAF ran `compare_fictional_flood_extents` in Preview and reported **succeeded**. The scenario manager recorded **PASSED** in 2.102 seconds. [Tool result](leaf-result.json) · [Logger excerpt](leaf-logger.txt)

Lens Studio's TypeScript compiler succeeded. The Preview emitted a UIKit text-measurement deprecation warning and substituted a supported depth format. The build and all checks above ran on the editor's simulated SPECS display. Physical-device comfort and tracking remain untested.
