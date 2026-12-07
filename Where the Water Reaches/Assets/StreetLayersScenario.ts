import { Scenario } from "Leaf.lspkg/Scenarios/scenario/Scenario";
import { DefaultLeafInteractor } from "Leaf.lspkg/Interactors/interactor/DefaultLeafInteractor";
import { findInteractableByName } from "Leaf.lspkg/Interactors/InteractableUtils";
import { findSceneObjectByName, nextFrame, waitUntil } from "Leaf.lspkg/Utils/common/Utils";
import { expect } from "Leaf.lspkg/Utils/common/Expect";
import { Interactable } from "InteractionKit.lspkg/Components/Interaction/Interactable/Interactable";
import { StreetLayers } from "./StreetLayers";

/**
 * Street layers loop with real Interaction Kit triggers:
 * walk my street → heat on by default → toggle air and flood (and heat off/on) → two pins via API and
 * one pinch on the ground → share shows a simulated summary → back restores the tabletop.
 */
@component
export class StreetLayersScenario extends Scenario {
  private interactor!: DefaultLeafInteractor;

  async run(): Promise<void> {
    this.interactor = new DefaultLeafInteractor();
    const street = findSceneObjectByName("Street Layers Controller")
      .getComponent(StreetLayers.getTypeName()) as StreetLayers;
    expect(street).toBeTruthy();
    if (street.isActive) await this.press("StreetBack");
    expect(street.tabletop.enabled).toBe(true);

    // 1. One pinch on the tabletop button walks out into the street layers.
    await this.press("WalkMyStreet");
    expect(street.isActive).toBe(true);
    expect(street.tabletop.enabled).toBe(false);
    expect(street.root.enabled).toBe(true);
    expect(street.heatOn).toBe(true);
    expect(street.airOn).toBe(false);
    expect(street.floodOn).toBe(false);
    expect(street.pinCount).toBe(0);
    expect(street.currentPinType).toBe("standing water");
    expect(this.text("StreetTitle")).toBe("On my street · sample data");
    expect(this.text("HeatLabel")).toBe("Sample surface temp · fictional");
    expect(this.text("ShadeLabel0")).toBe("Shade · 34°C");
    expect(this.text("OpenLabel")).toBe("Open paving · 44°C");
    expect(this.text("StreetStatus")).toBe("Pinch the ground to drop a pin");
    expect(findSceneObjectByName("StreetHeatLayer").enabled).toBe(true);
    expect(findSceneObjectByName("StreetAirLayer").enabled).toBe(false);
    expect(findSceneObjectByName("StreetFloodLayer").enabled).toBe(false);

    // 2. Layer toggles.
    await this.press("StreetAir");
    expect(street.airOn).toBe(true);
    expect(findSceneObjectByName("StreetAirLayer").enabled).toBe(true);
    expect(this.text("AirLabel")).toBe("Sample AQI 160 · fictional");
    await this.press("StreetFlood");
    expect(street.floodOn).toBe(true);
    expect(findSceneObjectByName("StreetFloodLayer").enabled).toBe(true);
    expect(this.text("FloodLabel0")).toBe("Sample flood depth 35 cm");
    await this.press("StreetHeat");
    expect(street.heatOn).toBe(false);
    expect(findSceneObjectByName("StreetHeatLayer").enabled).toBe(false);
    await this.press("StreetHeat");
    expect(street.heatOn).toBe(true);
    expect(street.airOn).toBe(true);
    expect(street.floodOn).toBe(true);

    // 3. Citizen pins: two through the API, then a real pinch on the ground with the "no shade" type.
    street.dropPin("standing water");
    street.dropPin("no shade", street.root.getTransform().getWorldTransform().multiplyPoint(new vec3(60, 0, -200)));
    expect(street.pinCount).toBe(2);
    await this.press("StreetPinShade");
    await nextFrame();
    expect(street.currentPinType).toBe("no shade");
    await this.press("StreetFloor");
    await waitUntil(() => street.pinCount === 3, 3000, () => "pins: " + street.pinCount);
    expect(this.pinLabel(3)).toBe("No shade · #3");
    expect(this.pinLabel(1)).toBe("Standing water · #1");

    // 4. Share: a simulated summary, never sent.
    await this.press("StreetShare");
    expect(street.shareSummary).toBe("3 reports ready\nsimulated, not sent");
    expect(findSceneObjectByName("StreetShareCard").enabled).toBe(true);
    expect(this.text("StreetShareText")).toBe("3 reports ready\nsimulated, not sent");

    // 5. Back to the tabletop.
    await this.press("StreetBack");
    expect(street.isActive).toBe(false);
    expect(street.root.enabled).toBe(false);
    expect(street.tabletop.enabled).toBe(true);
  }

  private async press(name: string): Promise<void> {
    await nextFrame();
    await this.interactor.trigger(this.interactable(name));
    await nextFrame();
  }

  private interactable(name: string): Interactable {
    const found = findInteractableByName(name);
    expect(found).toBeTruthy();
    return found as Interactable;
  }

  private text(name: string): string {
    return (findSceneObjectByName(name).getComponent("Text") as Text).text;
  }

  private pinLabel(index: number): string {
    const pin = findSceneObjectByName("StreetPin" + index);
    for (let i = 0; i < pin.getChildrenCount(); i++) {
      const child = pin.getChild(i);
      if (child.name === "PinLabel") return (child.getComponent("Text") as Text).text;
    }
    throw new Error("No label on pin " + index);
  }
}
