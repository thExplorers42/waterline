# Where the Water Reaches source assets

The runnable SPECS Lens is in [Where the Water Reaches.esproj](../Where%20the%20Water%20Reaches/Where%20the%20Water%20Reaches.esproj). The [design brief](../devpost/design-brief.md) remains a draft. The street, model waterlines and sample conditions are fictional.

- [TabletopStreet.gltf](TabletopStreet.gltf) is the source model. Regenerate it with `python3 prototype/make_street.py` from the worktree root.
- [FloodComparison.ts](FloodComparison.ts) is the UIKit controller source. Its imported copy in the Lens Studio project is wired to the two extent meshes, the condition label and the control host.
- [FloodComparisonScenario.ts](FloodComparisonScenario.ts) and [LeafIndex.ts](LeafIndex.ts) are the LEAF scenario and registration sources. Their imported copies live in the Lens Studio project.

Open the project in Lens Studio 5.25+, select **SPECS 27**, and choose **Evening Room** under Interactive Previews. Reset the Lens and click **Show sample B**. The waterline reaches the library steps, **Sample B** appears to the left, and the button changes to **Show sample A**. Click it again to return. For the automated check, run `compare_fictional_flood_extents` in LEAF's Preview target.

The model has five named meshes and 900 triangles. Both flood extents include the market. Only Sample B reaches the center of the library steps. The Lens uses Interaction Kit and UIKit 4.0.0, and the scene has no live-data feed or capture feature.
