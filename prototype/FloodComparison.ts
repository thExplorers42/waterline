import { Button } from "UIKit.lspkg/Scripts/Components/Button/Button";
import { ElementContent } from "UIKit.lspkg/Scripts/Components/Content/ElementContent";
import { addContentToElement } from "UIKit.lspkg/Scripts/Components/Content/ElementContentFactory";

/** Tabletop overview: compares two fictional, simulated flood samples on a model street. */
@component
export class FloodComparison extends BaseScriptComponent {
  @input buttonHost!: SceneObject;
  @input sampleLabel!: Text;
  @input sampleAExtent!: SceneObject;
  @input sampleBExtent!: SceneObject;

  private showingSampleB = false;
  private buttonLabel: ElementContent | null = null;

  get isShowingSampleB(): boolean {
    return this.showingSampleB;
  }

  onAwake(): void {
    this.showSample(false);
    this.createEvent("OnStartEvent").bind(() => {
      const button = this.buttonHost.createComponent(Button.getTypeName()) as Button;
      button.setVariant({ theme: "System3", shape: "Rectangle", style: "Primary" });
      button.size = new vec3(22, 6, 0.8);
      button.initialize();
      this.buttonLabel = addContentToElement(this.buttonHost, { text: "", textSize: 80 });
      this.showSample(this.showingSampleB);
      const unsubscribe = button.onTriggerUp.add(() => this.showSample(!this.showingSampleB));
      this.createEvent("OnDestroyEvent").bind(unsubscribe);
    });
  }

  showSample(showSampleB: boolean): void {
    this.showingSampleB = showSampleB;
    this.sampleAExtent.enabled = !showSampleB;
    this.sampleBExtent.enabled = showSampleB;
    this.sampleLabel.text = showSampleB ? "Sample B · 55 cm deep" : "Sample A · 20 cm deep";
    if (this.buttonLabel) this.buttonLabel.text = showSampleB ? "Show sample A" : "Show sample B";
  }
}
