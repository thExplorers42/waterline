import { Interactable } from "InteractionKit.lspkg/Components/Interaction/Interactable/Interactable";
import { InteractableManipulation } from "InteractionKit.lspkg/Components/Interaction/InteractableManipulation/InteractableManipulation";
import { Button } from "UIKit.lspkg/Scripts/Components/Button/Button";
import { ElementContent } from "UIKit.lspkg/Scripts/Components/Content/ElementContent";
import { addContentToElement } from "UIKit.lspkg/Scripts/Components/Content/ElementContentFactory";
import { FloodComparison } from "./FloodComparison";

/** Where an item rests: on the floor or in one of the shelf unit's cube rows. */
export type Place = "floor" | "low" | "mid" | "top";

interface Slot { row: number; col: number; }

interface DrillItem {
  host: SceneObject;
  mesh: SceneObject;
  ring: SceneObject | null;
  label: Text;
  name: string;
  index: number;
  size: vec3;
  slot: Slot | null;
  wet: boolean;
  hovered: boolean;
}

interface Tween { item: DrillItem; from: vec3; to: vec3; t: number; duration: number; }

/* Fictional, simulated scenario levels (cm above the floor). Not forecasts or real data. */
export const LEVEL_A_CM = 20;
export const LEVEL_B_CM = 55;

/* Poly Haven "wooden_display_shelves_01" (CC0): top surfaces of its usable cube rows, cube centres. */
const ROWS = [42, 80, 116];
const ROW_NAMES: Place[] = ["low", "mid", "top"];
const COLS = [-36, 0, 36];
const SHELF_TOP = 156;
const SHELF_Z = -12;
const SHELF_FRONT_Z = 6.6;
const SLOT_Z = -9;
const MAT_Z = 40;
const FLOOR_X = [-42, -13, 12, 41];
const STATION_DISTANCE_CM = 230;
const ASSUMED_EYE_HEIGHT_CM = 150;
const RISE_SECONDS = 4.0;
const SPREAD_SECONDS = 1.6;
const ARRIVE_SECONDS = 0.8;
const SETTLE_SECONDS = 0.35;
const FINALE_STEP = 0.28;
const WATER_OPACITY = 0.26;

const WHITE = new vec4(1, 1, 1, 1);
const HOVER = new vec4(1, 0.95, 0.7, 1);
const DRY = new vec4(0.55, 1, 0.72, 1);
const WET = new vec4(1, 0.74, 0.48, 1);
const WATER_TEXT = new vec4(0.78, 0.95, 1, 1);

/* requireAsset needs literal paths so the compiler bundles each clip. */
const SFX: { [key: string]: Asset } = {
  water_rise: requireAsset("./GeneratedSFX/water_rise.wav"),
  rain_bed: requireAsset("./GeneratedSFX/rain_bed.wav"),
  flooded: requireAsset("./GeneratedSFX/flooded.wav"),
  finale: requireAsset("./GeneratedSFX/finale.wav"),
  ready: requireAsset("./GeneratedSFX/ready.wav"),
  hover: requireAsset("./GeneratedSFX/hover.wav"),
  grab: requireAsset("./GeneratedSFX/grab.wav"),
  confirm: requireAsset("./GeneratedSFX/confirm.wav"),
  place: requireAsset("./GeneratedSFX/place.wav"),
};

/* Display names and real sizes (cm, station frame) of the Poly Haven / generated props. */
const ITEMS: { host: string; name: string; size: vec3 }[] = [
  { host: "DocumentsItem", name: "Documents", size: new vec3(31.0, 20.5, 23.2) },
  { host: "MedicinesItem", name: "First aid", size: new vec3(26.3, 4.9, 17.5) },
  { host: "PhotoAlbumItem", name: "Photos", size: new vec3(21.7, 26.6, 10.2) },
  { host: "PowerStripItem", name: "Power strip", size: new vec3(28.8, 5.6, 14.7) },
];

const easeOutBack = (k: number): number => {
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2);
};

@component
export class RoomDrill extends BaseScriptComponent {
  @input tabletop!: SceneObject;
  @input enterButton!: SceneObject;
  @input station!: SceneObject;
  @input water!: SceneObject;
  @input cameraObject!: SceneObject;

  private comparison!: FloodComparison;
  private items: DrillItem[] = [];
  private texts: { [name: string]: Text } = {};
  private switchLabel!: ElementContent;
  private waterSide: SceneObject | null = null;
  private waterBody: SceneObject | null = null;
  private waterline: SceneObject | null = null;
  private sweep: SceneObject | null = null;
  private waterMaterial: Material | null = null;
  private spreadTime = SPREAD_SECONDS;
  private targetLevel = LEVEL_A_CM;
  private startLevel = 0;
  private currentLevel = 0;
  private riseTime = RISE_SECONDS;
  private arriveTime = ARRIVE_SECONDS;
  private tabletopTime = 1;
  private finaleTime = -1;
  private onboardingDone = false;
  private floorY = -ASSUMED_EYE_HEIGHT_CM;
  private floorFound = false;
  private inRoom = false;
  private lastRelease = "";
  private hint = "";
  private sounds: { [name: string]: AudioComponent } = {};
  private wasComplete = false;
  private tweens: Tween[] = [];

  onAwake(): void {
    this.createEvent("OnStartEvent").bind(() => this.initialize());
    this.createEvent("UpdateEvent").bind(() => this.update());
  }

  /* ---------- public state, read by the LEAF scenario ---------- */

  get isInRoom(): boolean { return this.inRoom; }
  get level(): number { return this.targetLevel; }
  get waterHeight(): number { return this.currentLevel; }
  get isRising(): boolean { return this.spreadTime < SPREAD_SECONDS || this.riseTime < RISE_SECONDS; }
  get readyCount(): number { return this.items.filter((item) => this.isReady(item)).length; }
  get floorSource(): string { return this.floorFound ? "depth" : "assumed"; }
  get lastReleaseResult(): string { return this.lastRelease; }
  get isFinalePlaying(): boolean { return this.finaleTime >= 0; }
  placeOf(name: string): Place {
    const slot = this.item(name).slot;
    return slot ? ROW_NAMES[slot.row] : "floor";
  }

  /** Skip the remaining spread and rise (a pinch on an item does this too). */
  settleWater(): void {
    this.spreadTime = SPREAD_SECONDS;
    this.setSpread(1);
    this.riseTime = RISE_SECONDS;
    this.setWaterHeight(this.targetLevel);
    this.refresh();
  }

  /* ---------- setup ---------- */

  private initialize(): void {
    this.comparison = this.tabletop.getComponent(FloodComparison.getTypeName()) as FloodComparison;
    this.tabletopScale = this.tabletop.getTransform().getLocalScale();
    for (const name of ["DrillNotice", "DrillTitle", "DrillProgress", "DrillHint", "WaterLevelTag", "FloorTag",
      "TopShelfTag", "MidShelfTag", "LowShelfTag", "DrillMatTag"]) {
      this.texts[name] = this.findText(this.station, name);
    }
    this.layout();
    this.style(this.texts.WaterLevelTag, WATER_TEXT);
    this.waterSide = this.findChild(this.water, "WaterSide");
    this.waterBody = this.findChild(this.water, "Scene0");
    this.waterline = this.findChild(this.station, "WaterlineGlow");
    this.sweep = this.findChild(this.station, "FinaleSweep");
    if (this.sweep) this.sweep.enabled = false;
    const surface = this.findChild(this.water, "WaterSurface");
    const visual = surface ? surface.getComponent("Component.RenderMeshVisual") as RenderMeshVisual : null;
    this.waterMaterial = visual ? visual.mainMaterial : null;

    const itemsRoot = this.findChild(this.station, "DrillItems");
    if (!itemsRoot) throw new Error("Missing DrillItems");
    for (const spec of ITEMS) {
      const host = this.findChild(itemsRoot, spec.host);
      if (!host) throw new Error("Missing item " + spec.host);
      this.items.push(this.makeDraggable(host, spec.name, spec.size, this.items.length));
    }

    this.makeButton(this.enterButton, "See it in my room", 32, () => this.enterRoom(), 9, 110);
    this.switchLabel = this.makeButton(this.findChild(this.station, "SwitchLevel"), "Try sample B · 55 cm", 31,
      () => this.switchLevel());
    this.makeButton(this.findChild(this.station, "ResetDrill"), "Reset drill", 21, () => this.resetDrill());
    this.makeButton(this.findChild(this.station, "BackToStreet"), "Back to street", 25, () => this.returnToStreet());

    this.ensureListener();
    const stationFloor = this.findChild(this.station, "DepthGauge") || this.station;
    this.addSound("water_rise", "water_rise", stationFloor, 0.9);
    this.addSound("rain_bed", "rain_bed", stationFloor, 0.16);
    this.addSound("flooded", "flooded", stationFloor, 0.7);
    this.addSound("finale", "finale", this.station, 0.9);
    this.addSound("ready", "ready", this.station, 0.6);
    for (const item of this.items) {
      this.addSound("hover:" + item.name, "hover", item.host, 0.22);
      this.addSound("grab:" + item.name, "grab", item.host, 0.5);
      this.addSound("confirm:" + item.name, "confirm", item.host, 0.6);
      this.addSound("place:" + item.name, "place", item.host, 0.45);
    }

    this.station.enabled = false;
    this.water.enabled = false;
  }

  /** All station-relative layout lives here so it is reviewable in source. Header sits above the shelf. */
  private layout(): void {
    const at = (name: string, x: number, y: number, z: number): void => {
      const found = this.findChild(this.station, name);
      if (found) found.getTransform().setLocalPosition(new vec3(x, y, z));
    };
    at("DrillNotice", 0, 205, -8);
    at("DrillTitle", 0, 196, -8);
    at("DrillProgress", 0, 186, -8);
    at("DrillHint", 0, 176, -8);
    at("SwitchLevel", -32, 164, -8);
    at("ResetDrill", 0, 164, -8);
    at("BackToStreet", 31, 164, -8);
    at("FloorTag", -68, -3, 4);
    at("LowShelfTag", 61, ROWS[0] + 3, SHELF_FRONT_Z);
    at("MidShelfTag", 61, ROWS[1] + 3, SHELF_FRONT_Z);
    at("TopShelfTag", 61, ROWS[2] + 3, SHELF_FRONT_Z);
    at("DrillMatTag", 0, 1, MAT_Z + 19);
    this.texts.DrillNotice.text = "Simulated water · not a forecast";
    this.texts.LowShelfTag.text = ROWS[0] + " cm";
    this.texts.MidShelfTag.text = ROWS[1] + " cm";
    this.texts.TopShelfTag.text = ROWS[2] + " cm";
  }

  private ensureListener(): void {
    try {
      if (!this.cameraObject.getComponent("Component.AudioListenerComponent")) {
        this.cameraObject.createComponent("Component.AudioListenerComponent");
      }
    } catch (error) {
      print("[RoomDrill] audio listener unavailable (" + error + ")");
    }
  }

  private addSound(name: string, clip: string, owner: SceneObject, volume: number): void {
    const audio = owner.createComponent("Component.AudioComponent") as AudioComponent;
    audio.audioTrack = SFX[clip] as AudioTrackAsset;
    audio.volume = volume;
    try {
      // Sound comes from where it happens: the item you touch, the water at the shelf.
      audio.spatialAudio.enabled = true;
      audio.spatialAudio.positionEffect.enabled = true;
      audio.spatialAudio.distanceEffect.enabled = false;
    } catch (error) {
      // Spatial audio is optional; the cue still plays.
    }
    this.sounds[name] = audio;
  }

  private play(name: string, loops = 1): void {
    const audio = this.sounds[name];
    if (!audio || !this.inRoom) return;
    if (audio.isPlaying()) audio.stop(false);
    audio.play(loops);
  }

  private makeButton(host: SceneObject | null, text: string, width: number, onRelease: () => void,
    height = 9, textSize = 110): ElementContent {
    if (!host) throw new Error("Missing button host for " + text);
    const button = host.createComponent(Button.getTypeName()) as Button;
    button.setVariant({ theme: "System3", shape: "Rectangle", style: "Primary" });
    button.size = new vec3(width, height, 0.8);
    button.initialize();
    const label = addContentToElement(host, { text, textSize });
    const remove = button.onTriggerUp.add(onRelease);
    this.createEvent("OnDestroyEvent").bind(remove);
    return label;
  }

  private makeDraggable(host: SceneObject, name: string, size: vec3, index: number): DrillItem {
    const label = this.findText(host, "ItemLabel");
    const mesh = this.findChild(host, host.name + " Mesh");
    if (!mesh) throw new Error("Missing mesh for " + name);
    const collider = host.createComponent("Physics.ColliderComponent");
    const shape = Shape.createBoxShape();
    // Generous invisible hit slop: every target is at least 14 cm (about 5 degrees at 1.6 m).
    shape.size = new vec3(Math.max(18, size.x + 4), Math.max(14, size.y + 6), Math.max(14, size.z + 4));
    collider.shape = shape;
    const interactable = host.createComponent(Interactable.getTypeName()) as Interactable;
    interactable.targetingMode = 3;
    interactable.enableInstantDrag = true;
    interactable.allowMultipleInteractors = false;
    const manipulation = host.createComponent(InteractableManipulation.getTypeName()) as InteractableManipulation;
    manipulation.setCanTranslate(true);
    manipulation.setCanRotate(false);
    manipulation.setCanScale(false);
    const item: DrillItem = {
      host, mesh, ring: this.findChild(host, "ContactRing"), label, name, index, size, slot: null, wet: false, hovered: false,
    };
    interactable.onHoverEnter.add(() => this.hover(item, true));
    interactable.onHoverExit.add(() => this.hover(item, false));
    manipulation.onManipulationStart.add(() => this.grab(item));
    manipulation.onManipulationEnd.add(() => this.release(item));
    return item;
  }

  /* ---------- flow ---------- */

  private enterRoom(): void {
    this.targetLevel = this.comparison.isShowingSampleB ? LEVEL_B_CM : LEVEL_A_CM;
    const cameraTransform = this.cameraObject.getTransform();
    const eye = cameraTransform.getWorldPosition();
    const look = cameraTransform.getWorldRotation().multiplyVec3(new vec3(0, 0, -1));
    let flat = new vec3(look.x, 0, look.z);
    flat = flat.length > 0.01 ? flat.normalize() : new vec3(0, 0, -1);

    this.floorFound = false;
    this.floorY = eye.y - ASSUMED_EYE_HEIGHT_CM;
    this.findFloor(eye, flat);

    const stationTransform = this.station.getTransform();
    stationTransform.setWorldPosition(new vec3(eye.x + flat.x * STATION_DISTANCE_CM, this.floorY,
      eye.z + flat.z * STATION_DISTANCE_CM));
    stationTransform.setWorldRotation(quat.angleAxis(Math.atan2(-flat.x, -flat.z), vec3.up()));
    this.water.getTransform().setWorldPosition(new vec3(eye.x, this.floorY, eye.z));

    // Arrival: the street model folds away while the shelf grows in with a soft overshoot.
    this.tabletopTime = 0;
    this.arriveTime = 0;
    stationTransform.setLocalScale(new vec3(0.01, 0.01, 0.01));
    this.station.enabled = true;
    this.water.enabled = true;
    this.inRoom = true;
    this.play("rain_bed", -1);
    this.resetDrill();
  }

  private findFloor(eye: vec3, flat: vec3): void {
    try {
      const worldQuery = require("LensStudio:WorldQueryModule") as WorldQueryModule;
      const session = worldQuery.createHitTestSession();
      session.start();
      const start = eye.add(flat.uniformScale(40));
      const end = start.add(new vec3(0, -400, 0));
      session.hitTest(start, end, (hit: WorldQueryHitTestResult | null) => {
        session.stop();
        if (!hit || hit.normal.y < 0.8 || eye.y - hit.position.y < 60) {
          print("[RoomDrill] floor: no depth hit, using assumed eye height");
          return;
        }
        this.floorFound = true;
        this.placeFloor(hit.position.y);
        print("[RoomDrill] floor: depth hit " + (eye.y - hit.position.y).toFixed(1) + " cm below eyes");
      });
    } catch (error) {
      print("[RoomDrill] floor: world query unavailable (" + error + ")");
    }
  }

  private placeFloor(y: number): void {
    this.floorY = y;
    const stationTransform = this.station.getTransform();
    const s = stationTransform.getWorldPosition();
    stationTransform.setWorldPosition(new vec3(s.x, y, s.z));
    const w = this.water.getTransform().getWorldPosition();
    this.water.getTransform().setWorldPosition(new vec3(w.x, y + this.currentLevel, w.z));
    this.updateFloorTag();
  }

  private updateFloorTag(): void {
    this.texts.FloorTag.text = this.floorFound ? "0 cm\nfloor (depth)" : "0 cm\nfloor (assumed)";
  }

  private switchLevel(): void {
    const toB = this.targetLevel !== LEVEL_B_CM;
    this.comparison.showSample(toB);
    this.finaleTime = -1;
    this.riseTo(toB ? LEVEL_B_CM : LEVEL_A_CM);
    this.refresh();
  }

  resetDrill(): void {
    this.tweens = [];
    for (const item of this.items) this.setPlace(item, null, false);
    this.lastRelease = "";
    this.finaleTime = -1;
    this.onboardingDone = false;
    this.wasComplete = false;
    if (this.sweep) this.sweep.enabled = false;
    this.currentLevel = 0;
    this.setWaterHeight(0);
    this.spreadTime = 0;
    this.setSpread(0.04);
    this.riseTo(this.targetLevel);
    this.updateFloorTag();
    this.refresh();
  }

  private returnToStreet(): void {
    for (const name in this.sounds) if (this.sounds[name].isPlaying()) this.sounds[name].stop(false);
    this.inRoom = false;
    this.station.enabled = false;
    this.water.enabled = false;
    this.tabletop.getTransform().setLocalScale(this.tabletopScale);
    this.tabletop.enabled = true;
  }

  private riseTo(level: number): void {
    this.startLevel = this.currentLevel;
    this.targetLevel = level;
    this.riseTime = 0;
    if (level > this.startLevel) this.play("water_rise");
  }

  /* ---------- per-frame ---------- */

  private tabletopScale = new vec3(0.85, 0.85, 0.85);

  private update(): void {
    const dt = getDeltaTime();
    if (this.tabletopTime < 1) this.foldTabletop(dt);
    if (!this.inRoom) return;
    if (this.arriveTime < ARRIVE_SECONDS) {
      this.arriveTime = Math.min(ARRIVE_SECONDS, this.arriveTime + dt);
      const s = Math.max(0.01, easeOutBack(this.arriveTime / ARRIVE_SECONDS));
      this.station.getTransform().setLocalScale(new vec3(s, s, s));
    }
    if (this.spreadTime < SPREAD_SECONDS) {
      this.spreadTime = Math.min(SPREAD_SECONDS, this.spreadTime + dt);
      const k = this.spreadTime / SPREAD_SECONDS;
      this.setSpread(0.04 + 0.96 * (1 - (1 - k) * (1 - k)));
      this.refresh();
    } else if (this.riseTime < RISE_SECONDS) {
      this.riseTime = Math.min(RISE_SECONDS, this.riseTime + dt);
      const k = this.riseTime / RISE_SECONDS;
      const eased = k * k * (3 - 2 * k);
      this.setWaterHeight(this.startLevel + (this.targetLevel - this.startLevel) * eased);
      this.refresh();
    }
    this.updateTweens(dt);
    this.updateIdle();
    this.updateFinale(dt);
  }

  private foldTabletop(dt: number): void {
    this.tabletopTime = Math.min(1, this.tabletopTime + dt / 0.35);
    const k = this.tabletopTime;
    const s = this.tabletopScale.uniformScale(Math.max(0.01, 1 - k * k));
    this.tabletop.getTransform().setLocalScale(s);
    if (k >= 1) {
      this.tabletop.enabled = false;
      this.tabletop.getTransform().setLocalScale(this.tabletopScale);
    }
  }

  /** Items gently pulse in sequence until the first one is moved: the targets announce themselves. */
  private updateIdle(): void {
    const t = getTime();
    for (const item of this.items) {
      let s = item.hovered ? 1.07 : 1;
      if (!this.onboardingDone && !this.isRising && !item.slot) {
        const phase = (t * 1.4 - item.index * 0.35) % 2.8;
        if (phase > 0 && phase < 0.6) s *= 1 + 0.08 * Math.sin((phase / 0.6) * Math.PI);
      }
      if (!this.isTweening(item) && this.finaleTime < 0) item.mesh.getTransform().setLocalScale(new vec3(100 * s, 100 * s, 100 * s));
      this.updateContactRing(item);
    }
  }

  private updateContactRing(item: DrillItem): void {
    if (!item.ring) return;
    const position = item.host.getTransform().getLocalPosition();
    const bottom = position.y - item.size.y / 2;
    const top = position.y + item.size.y / 2;
    const touching = this.currentLevel > bottom + 0.3 && this.currentLevel < top + 1.5;
    item.ring.enabled = touching && this.currentLevel > 0.5;
    if (touching) {
      const ring = item.ring.getTransform();
      ring.setLocalPosition(new vec3(0, this.currentLevel - position.y, 0));
      ring.setLocalScale(new vec3(100 * (item.size.x + 3), 100, 100 * (item.size.z + 3)));
    }
  }

  private updateTweens(dt: number): void {
    for (const tween of this.tweens) {
      tween.t = Math.min(tween.duration, tween.t + dt);
      const k = easeOutBack(tween.t / tween.duration);
      const p = tween.from.add(tween.to.sub(tween.from).uniformScale(k));
      tween.item.host.getTransform().setLocalPosition(p);
    }
    this.tweens = this.tweens.filter((tween) => tween.t < tween.duration);
  }

  private isTweening(item: DrillItem): boolean {
    return this.tweens.some((tween) => tween.item === item);
  }

  /** Finale: each item pops in turn (0.28 s apart, rising bells), then a light sweeps up the shelf. */
  private updateFinale(dt: number): void {
    if (this.finaleTime < 0) return;
    this.finaleTime += dt;
    const t = this.finaleTime;
    for (const item of this.items) {
      const local = t - item.index * FINALE_STEP;
      const pop = local > 0 && local < 0.4 ? 1 + 0.16 * Math.sin((local / 0.4) * Math.PI) : 1;
      item.mesh.getTransform().setLocalScale(new vec3(100 * pop, 100 * pop, 100 * pop));
    }
    const progress = this.texts.DrillProgress.getSceneObject().getTransform();
    const k = Math.min(1, Math.max(0, (t - 1.1) / 0.5));
    const grow = t < 1.1 ? 1 : 1 + 0.25 * (1 - k) * Math.sin(k * Math.PI);
    progress.setLocalScale(new vec3(grow, grow, grow));
    if (this.sweep) {
      const sweepK = Math.min(1, Math.max(0, (t - 1.0) / 1.0));
      this.sweep.enabled = sweepK > 0 && sweepK < 1;
      const y = this.currentLevel + (SHELF_TOP + 2 - this.currentLevel) * (1 - Math.pow(1 - sweepK, 2));
      this.sweep.getTransform().setLocalPosition(new vec3(0, y, SHELF_Z));
    }
    if (t > 2.4) {
      this.finaleTime = -1;
      if (this.sweep) this.sweep.enabled = false;
      progress.setLocalScale(vec3.one());
    }
  }

  private setSpread(scale: number): void {
    if (this.waterBody) this.waterBody.getTransform().setLocalScale(new vec3(scale, 1, scale));
    if (this.waterMaterial) {
      try {
        (this.waterMaterial.mainPass as any).waterOpacity = WATER_OPACITY * Math.min(1, scale * 1.4);
      } catch (error) {
        // Older material without the parameter: keep its own opacity.
      }
    }
  }

  private setWaterHeight(height: number): void {
    if (this.waterline) {
      const glow = this.waterline.getTransform();
      const p = glow.getWorldPosition();
      glow.setWorldPosition(new vec3(p.x, this.floorY + Math.max(0.3, height), p.z));
      this.waterline.enabled = height > 0.5;
    }
    this.currentLevel = height;
    const w = this.water.getTransform().getWorldPosition();
    this.water.getTransform().setWorldPosition(new vec3(w.x, this.floorY + Math.max(0.3, height), w.z));
    if (this.waterSide) this.waterSide.getTransform().setLocalScale(new vec3(1, Math.max(0.3, height), 1));
    const tag = this.texts.WaterLevelTag;
    tag.getSceneObject().getTransform().setLocalPosition(new vec3(-36, Math.max(2, height) + 4, 18));
    tag.text = (this.isRising ? (this.targetLevel >= this.startLevel ? "Rising · " : "Falling · ") : "")
      + Math.round(height) + " cm · simulated";
  }

  /* ---------- interaction ---------- */

  private hover(item: DrillItem, on: boolean): void {
    item.hovered = on;
    if (on) this.play("hover:" + item.name);
    this.refresh();
  }

  private grab(item: DrillItem): void {
    if (!this.inRoom) return;
    // A pinch skips ahead: water that is still moving settles at once.
    if (this.isRising) this.settleWater();
    this.onboardingDone = true;
    this.play("grab:" + item.name);
  }

  private release(item: DrillItem): void {
    if (!this.inRoom) return;
    const local = this.station.getTransform().getInvertedWorldTransform()
      .multiplyPoint(item.host.getTransform().getWorldPosition());
    const overShelf = Math.abs(local.x) <= 62 && local.z >= -46 && local.z <= 24;
    const bottom = local.y - item.size.y / 2;
    let slot: Slot | null = null;
    if (overShelf && bottom >= ROWS[0] - 16) slot = this.slotFor(item, local.x, bottom);
    print("[RoomDrill] release " + item.name + " at local (" + local.x.toFixed(1) + ", " + local.y.toFixed(1) + ", "
      + local.z.toFixed(1) + ") -> " + (slot ? ROW_NAMES[slot.row] + " " + slot.col : "floor"));
    this.setPlace(item, slot, true);
    if (!slot) {
      this.lastRelease = local.y > 15 ? "missed" : "floor";
      this.hint = local.y > 15 ? "Missed · " + item.name + "\nis back on the floor" : item.name + "\nis still on the floor";
      this.play("place:" + item.name);
    } else {
      this.lastRelease = ROW_NAMES[slot.row];
      this.play(this.isReady(item) ? "confirm:" + item.name : "place:" + item.name);
    }
    this.refresh();
  }

  /** Nearest cube row to where the item's base was let go, then the nearest free cube in it. */
  private slotFor(item: DrillItem, x: number, bottom: number): Slot | null {
    let row = 0;
    for (let r = 1; r < ROWS.length; r++) if (Math.abs(bottom - ROWS[r]) < Math.abs(bottom - ROWS[row])) row = r;
    const taken = (r: number, c: number): boolean =>
      this.items.some((other) => other !== item && other.slot !== null && other.slot.row === r && other.slot.col === c);
    const order = [0, 1, 2].sort((a, b) => Math.abs(COLS[a] - x) - Math.abs(COLS[b] - x));
    for (const rr of [row, row + 1, row - 1, row + 2, row - 2]) {
      if (rr < 0 || rr >= ROWS.length) continue;
      for (const c of order) if (!taken(rr, c)) return { row: rr, col: c };
    }
    return null;
  }

  private setPlace(item: DrillItem, slot: Slot | null, animate: boolean): void {
    item.slot = slot;
    const half = item.size.y / 2;
    const target = slot
      ? new vec3(COLS[slot.col], ROWS[slot.row] + half + 0.2, SLOT_Z)
      : new vec3(FLOOR_X[item.index], half + 0.6, MAT_Z);
    const transform = item.host.getTransform();
    this.tweens = this.tweens.filter((tween) => tween.item !== item);
    if (animate) {
      this.tweens.push({ item, from: target.add(new vec3(0, 7, 0)), to: target, t: 0, duration: SETTLE_SECONDS });
      transform.setLocalPosition(target.add(new vec3(0, 7, 0)));
    } else {
      transform.setLocalPosition(target);
    }
    // One label per item: on the floor it floats just above; on the shelf it sits on the cube's front lip.
    const labelTransform = item.label.getSceneObject().getTransform();
    labelTransform.setLocalPosition(slot
      ? new vec3(0, -half - 4.5, SHELF_FRONT_Z + 2 - SLOT_Z)
      : new vec3(0, half + 17, 4));
    labelTransform.setLocalRotation(quat.angleAxis((slot ? -12 : -35) * MathUtils.DegToRad, vec3.right()));
  }

  private surfaceOf(item: DrillItem): number {
    return item.slot ? ROWS[item.slot.row] : 0;
  }

  private isReady(item: DrillItem): boolean {
    return this.surfaceOf(item) > this.targetLevel;
  }

  private refresh(): void {
    let ready = 0;
    let flooded = 0;
    for (const item of this.items) {
      const wetNow = this.surfaceOf(item) < this.currentLevel - 0.5;
      if (wetNow && !item.wet && item.slot) this.play("flooded");
      item.wet = wetNow;
      if (this.isReady(item)) {
        ready++;
        item.label.text = item.name + "\ndry";
        this.style(item.label, item.hovered ? HOVER : DRY);
      } else if (wetNow) {
        flooded++;
        item.label.text = item.name + (item.slot ? "\nflooded" : "\nunder water");
        this.style(item.label, item.hovered ? HOVER : WET);
      } else {
        item.label.text = item.name;
        this.style(item.label, item.hovered ? HOVER : WHITE);
      }
    }
    const level = this.targetLevel;
    const sample = level === LEVEL_B_CM ? "B" : "A";
    this.switchLabel.text = level === LEVEL_B_CM ? "Try sample A · 20 cm" : "Try sample B · 55 cm";
    this.texts.DrillTitle.text = "Fictional sample " + sample + " · " + level + " cm";
    const complete = ready === this.items.length;
    const settled = complete && !this.isRising;
    if (settled && !this.wasComplete) {
      this.finaleTime = 0;
      this.play("finale");
    }
    this.wasComplete = settled;
    this.texts.DrillProgress.text = "Ready: " + ready + "/" + this.items.length + " above the line";
    this.style(this.texts.DrillProgress, complete ? DRY : WHITE);
    this.texts.DrillMatTag.text = complete ? "Ready: 4/4 · all above the line" : "Ready: " + ready + "/" + this.items.length;
    this.style(this.texts.DrillMatTag, complete ? DRY : WHITE);

    const lowFlooded = this.items.some((item) => item.slot !== null && item.wet);
    let hint: string;
    if (this.spreadTime < SPREAD_SECONDS) {
      hint = "Water is reaching your room";
    } else if (this.isRising) {
      hint = "Look down · " + (level >= this.startLevel ? "rising" : "falling") + " to " + level + " cm";
    } else if (complete) {
      hint = level === LEVEL_A_CM ? "All dry at 20 cm\nNow try sample B" : "Drill complete\nOnly the upper cubes stay dry";
    } else if (lowFlooded) {
      hint = "Low cubes flooded\nMove items higher";
    } else if (this.lastRelease === "missed" || this.lastRelease === "floor") {
      hint = this.hint;
    } else if (this.lastRelease === "shown" && this.hint) {
      hint = this.hint;
    } else {
      hint = "Lift each item above the line";
      this.hint = "";
    }
    this.texts.DrillHint.text = hint;
    if (this.lastRelease === "missed" || this.lastRelease === "floor") this.lastRelease = "shown";
    else if (this.lastRelease !== "shown") this.hint = "";
  }

  /* ---------- helpers ---------- */

  private item(name: string): DrillItem {
    const found = this.items.find((item) => item.name === name);
    if (!found) throw new Error("No drill item " + name);
    return found;
  }

  private style(text: Text, color: vec4): void {
    text.textFill.color = color;
  }

  private findChild(root: SceneObject, name: string): SceneObject | null {
    for (let i = 0; i < root.getChildrenCount(); i++) {
      const child = root.getChild(i);
      if (child.name === name) return child;
      const deeper = this.findChild(child, name);
      if (deeper) return deeper;
    }
    return null;
  }

  private findText(root: SceneObject, name: string): Text {
    const found = this.findChild(root, name);
    if (!found) throw new Error("Missing text " + name);
    return found.getComponent("Text");
  }
}
