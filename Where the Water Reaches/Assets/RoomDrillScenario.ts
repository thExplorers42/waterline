import { Scenario } from "Leaf.lspkg/Scenarios/scenario/Scenario";
import { DefaultLeafInteractor } from "Leaf.lspkg/Interactors/interactor/DefaultLeafInteractor";
import { findInteractableByName } from "Leaf.lspkg/Interactors/InteractableUtils";
import { findSceneObjectByName, nextFrame, waitUntil } from "Leaf.lspkg/Utils/common/Utils";
import { expect } from "Leaf.lspkg/Utils/common/Expect";
import { ElementContent } from "UIKit.lspkg/Scripts/Components/Content/ElementContent";
import { Interactable } from "InteractionKit.lspkg/Components/Interaction/Interactable/Interactable";
import { FloodComparison } from "./FloodComparison";
import { RoomDrill } from "./RoomDrill";

const ITEMS = ["Documents", "First aid", "Photos", "Power strip"];
const HOSTS: { [name: string]: string } = {
  "Documents": "DocumentsItem", "First aid": "MedicinesItem",
  "Photos": "PhotoAlbumItem", "Power strip": "PowerStripItem",
};

/**
 * Full room-drill loop with real Interaction Kit triggers and drags:
 * enter room → water rises → a missed drop recovers → 4/4 at sample A →
 * switch to sample B floods the low shelf (2/4) → move up → 4/4 → reset → back to street.
 */
@component
export class RoomDrillScenario extends Scenario {
  private interactor!: DefaultLeafInteractor;
  private drill!: RoomDrill;

  async run(): Promise<void> {
    this.interactor = new DefaultLeafInteractor();
    this.drill = findSceneObjectByName("Room Drill Controller").getComponent(RoomDrill.getTypeName()) as RoomDrill;
    const comparison = findSceneObjectByName("Flood Tabletop").getComponent(FloodComparison.getTypeName()) as FloodComparison;
    expect(this.drill).toBeTruthy();
    if (this.drill.isInRoom) await this.press("BackToStreet");
    if (comparison.isShowingSampleB) await this.press("CompareSamples");

    // 1. Start → one pinch takes the overview into the room.
    expect(this.text("OnboardingLine")).toBe("Two fictional flood levels\nSee one life-size in your room");
    await this.press("SeeInRoom");
    expect(this.drill.isInRoom).toBe(true);
    // The tabletop folds away over 0.35 s before it is disabled.
    await waitUntil(() => !findSceneObjectByName("Flood Tabletop").enabled, 2000, () => "tabletop still enabled");
    expect(findSceneObjectByName("Drill Station").enabled).toBe(true);
    expect(findSceneObjectByName("Room Water").enabled).toBe(true);
    expect(this.drill.isRising).toBe(true);
    await this.waitForWater();
    expect(this.drill.waterHeight).toBeCloseTo(20, 1);
    expect(this.text("WaterLevelTag")).toBe("20 cm · simulated");
    expect(this.text("DrillNotice")).toBe("Simulated water · not a forecast");
    expect(this.text("DrillTitle")).toBe("Fictional sample A · 20 cm");
    expect(this.text("DrillProgress")).toBe("Ready: 0/4 above the line");
    for (const name of ITEMS) expect(this.itemLabel(name)).toBe(name + "\nunder water");

    // 2. Mistake: let go beside the shelf → the item returns to the floor with a visible hint.
    await this.dragTo("Power strip", new vec3(100, 30, 40));
    expect(this.drill.lastReleaseResult).toBe("shown");
    expect(this.drill.placeOf("Power strip")).toBe("floor");
    expect(this.text("DrillHint")).toBe("Missed · Power strip\nis back on the floor");

    // 3. Core loop at sample A: two to the low shelf, two to the top shelf.
    await this.dragTo("First aid", new vec3(0, 48, -9));
    await this.dragTo("Power strip", new vec3(36, 48, -9));
    await this.dragTo("Documents", new vec3(-36, 93, -9));
    await this.dragTo("Photos", new vec3(36, 96, -9));
    expect(this.drill.placeOf("First aid")).toBe("low");
    expect(this.drill.placeOf("Power strip")).toBe("low");
    expect(this.drill.placeOf("Documents")).toBe("mid");
    expect(this.drill.placeOf("Photos")).toBe("mid");
    expect(this.drill.readyCount).toBe(4);
    expect(this.text("DrillProgress")).toBe("Ready: 4/4 above the line");
    expect(this.text("DrillMatTag")).toBe("Ready: 4/4 · all above the line");
    expect(this.text("DrillHint")).toBe("All dry at 20 cm\nNow try sample B");
    for (const name of ITEMS) expect(this.itemLabel(name)).toBe(name + "\ndry");

    // 4. Try sample B: water rises past the low shelf and those items are flagged on the item itself.
    expect(this.buttonText("SwitchLevel")).toBe("Try sample B · 55 cm");
    await this.press("SwitchLevel");
    await this.waitForWater();
    expect(this.drill.level).toBe(55);
    expect(comparison.isShowingSampleB).toBe(true);
    expect(this.text("DrillTitle")).toBe("Fictional sample B · 55 cm");
    expect(this.text("WaterLevelTag")).toBe("55 cm · simulated");
    expect(this.drill.readyCount).toBe(2);
    expect(this.text("DrillProgress")).toBe("Ready: 2/4 above the line");
    expect(this.itemLabel("First aid")).toBe("First aid\nflooded");
    expect(this.itemLabel("Power strip")).toBe("Power strip\nflooded");
    expect(this.text("DrillHint")).toBe("Low cubes flooded\nMove items higher");
    expect(this.buttonText("SwitchLevel")).toBe("Try sample A · 20 cm");

    // 5. Recover: move both up → end state.
    await this.dragTo("First aid", new vec3(-36, 122, -9));
    await this.dragTo("Power strip", new vec3(0, 122, -9));
    expect(this.drill.placeOf("First aid")).toBe("top");
    expect(this.drill.placeOf("Power strip")).toBe("top");
    expect(this.drill.readyCount).toBe(4);
    expect(this.text("DrillProgress")).toBe("Ready: 4/4 above the line");
    expect(this.text("DrillHint")).toBe("Drill complete\nOnly the upper cubes stay dry");
    expect(this.drill.isFinalePlaying).toBe(true);

    // 6. Try again: reset re-runs the rise at the same level with every item back on the floor.
    await this.press("ResetDrill");
    expect(this.drill.isRising).toBe(true);
    await this.waitForWater();
    expect(this.drill.level).toBe(55);
    expect(this.drill.readyCount).toBe(0);
    for (const name of ITEMS) expect(this.drill.placeOf(name)).toBe("floor");
    expect(this.text("DrillProgress")).toBe("Ready: 0/4 above the line");

    // 7. Back to the street overview, which remembers the chosen sample.
    await this.press("BackToStreet");
    expect(this.drill.isInRoom).toBe(false);
    expect(findSceneObjectByName("Flood Tabletop").enabled).toBe(true);
    expect(findSceneObjectByName("Drill Station").enabled).toBe(false);
    expect(findSceneObjectByName("Room Water").enabled).toBe(false);
    expect(this.text("SampleLabel")).toBe("Sample B · 55 cm deep");
    await this.press("CompareSamples");
    expect(this.text("SampleLabel")).toBe("Sample A · 20 cm deep");
  }

  private async press(name: string): Promise<void> {
    await nextFrame();
    await this.interactor.trigger(this.interactable(name));
    await nextFrame();
  }

  /**
   * Real Interaction Kit pinch-drag-release that steers the held item toward `targetLocal`
   * (drill-station space). Far-field manipulation amplifies ray motion, so the per-update
   * vector is closed-loop: it estimates that gain from observed motion and aims at the target.
   */
  private async dragTo(name: string, targetLocal: vec3, durationMs = 2500): Promise<void> {
    const target = this.interactable(HOSTS[name]);
    const host = findSceneObjectByName(HOSTS[name]).getTransform();
    const station = findSceneObjectByName("Drill Station").getTransform();
    const command = new vec3(0, 0, 0);
    let gain = 0.3;
    let previous: vec3 | undefined;
    let previousStep = 0;
    const toLocal = (): vec3 => station.getInvertedWorldTransform().multiplyPoint(host.getWorldPosition());
    const remove = target.onDragUpdate.add(() => {
      const local = toLocal();
      if (previous && previousStep > 0.05) {
        const ratio = local.sub(previous).length / previousStep;
        if (ratio > 0.05) gain = Math.max(0.02, Math.min(0.5, 0.35 / ratio));
      }
      const step = targetLocal.sub(local).uniformScale(gain);
      const world = station.getWorldRotation().multiplyVec3(step);
      command.x = world.x;
      command.y = world.y;
      command.z = world.z;
      previous = local;
      previousStep = step.length;
    });
    try {
      await nextFrame();
      await this.interactor.drag(target, command, durationMs);
    } finally {
      remove();
    }
    await nextFrame();
    await nextFrame();
  }

  private async waitForWater(): Promise<void> {
    await waitUntil(() => !this.drill.isRising, 9000, () => "water still moving at " + this.drill.waterHeight);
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

  private buttonText(name: string): string {
    return (findSceneObjectByName(name).getComponent(ElementContent.getTypeName()) as ElementContent).text;
  }

  private itemLabel(name: string): string {
    const host = findSceneObjectByName(HOSTS[name]);
    for (let i = 0; i < host.getChildrenCount(); i++) {
      const child = host.getChild(i);
      if (child.name === "ItemLabel") return (child.getComponent("Text") as Text).text;
    }
    throw new Error("No label on " + name);
  }
}
