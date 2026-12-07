import { Scenario } from "Leaf.lspkg/Scenarios/scenario/Scenario";
import { DefaultLeafInteractor } from "Leaf.lspkg/Interactors/interactor/DefaultLeafInteractor";
import { findInteractableByName } from "Leaf.lspkg/Interactors/InteractableUtils";
import { findSceneObjectByName, nextFrame } from "Leaf.lspkg/Utils/common/Utils";
import { expect } from "Leaf.lspkg/Utils/common/Expect";
import { ElementContent } from "UIKit.lspkg/Scripts/Components/Content/ElementContent";

@component
export class FloodComparisonScenario extends Scenario {
  async run(): Promise<void> {
    const button = findInteractableByName("CompareSamples");
    expect(button).toBeTruthy();

    const text = (name: string): Text => findSceneObjectByName(name).getComponent("Text");
    const sampleLabel = text("SampleLabel");
    const buttonLabel = findSceneObjectByName("CompareSamples")
      .getComponent(ElementContent.getTypeName()) as ElementContent;
    const sampleA = findSceneObjectByName("SampleAExtent");
    const sampleB = findSceneObjectByName("SampleBExtent");

    // Leave any room session from an earlier scenario and start from sample A.
    const roomBack = findSceneObjectByName("BackToStreet");
    if (findSceneObjectByName("Drill Station").enabled && roomBack) {
      await new DefaultLeafInteractor().trigger(findInteractableByName("BackToStreet"));
      await nextFrame();
    }
    if (sampleB.enabled) {
      await new DefaultLeafInteractor().trigger(button);
      await nextFrame();
    }
    expect(text("SimulationNotice").text).toBe("Fictional street · Simulated flood extent");
    expect(text("OnboardingLine").text).toBe("Two fictional flood levels\nSee one life-size in your room");
    expect(findInteractableByName("SeeInRoom")).toBeTruthy();
    expect(text("MarketLabel").text).toBe("Market");
    expect(text("LibraryLabel").text).toBe("Library");
    this.expectSample(sampleA, sampleB, sampleLabel, buttonLabel, false);

    const interactor = new DefaultLeafInteractor();
    await interactor.trigger(button);
    await nextFrame();
    this.expectSample(sampleA, sampleB, sampleLabel, buttonLabel, true);

    await interactor.trigger(button);
    await nextFrame();
    this.expectSample(sampleA, sampleB, sampleLabel, buttonLabel, false);
  }

  private expectSample(
    sampleA: SceneObject,
    sampleB: SceneObject,
    sampleLabel: Text,
    buttonLabel: ElementContent,
    showingB: boolean,
  ): void {
    expect(sampleA.enabled).toBe(!showingB);
    expect(sampleB.enabled).toBe(showingB);
    expect(sampleLabel.text).toBe(showingB ? "Sample B · 55 cm deep" : "Sample A · 20 cm deep");
    expect(buttonLabel.text).toBe(showingB ? "Show sample A" : "Show sample B");
  }
}
