import { scenariosIndex } from "Leaf.lspkg/Scenarios/decorator/ScenarioIndexDecorator";
import { ScenarioMetadata } from "Leaf.lspkg/Scenarios/scenario/ScenarioMetadata";
import { FloodComparisonScenario } from "./FloodComparisonScenario";
import { RoomDrillScenario } from "./RoomDrillScenario";
import { StreetLayersScenario } from "./StreetLayersScenario";

@component
export class LeafIndex extends BaseScriptComponent {
  @scenariosIndex
  static scenariosIndex: ScenarioMetadata[] = [
    { id: "compare_fictional_flood_extents", typename: FloodComparisonScenario.getTypeName() },
    { id: "room_drill_full_loop", typename: RoomDrillScenario.getTypeName() },
    { id: "street_layers_full_loop", typename: StreetLayersScenario.getTypeName() },
  ];
}
