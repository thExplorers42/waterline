import { Interactable } from "InteractionKit.lspkg/Components/Interaction/Interactable/Interactable";
import { InteractorEvent } from "InteractionKit.lspkg/Core/Interactor/InteractorEvent";
import { Button } from "UIKit.lspkg/Scripts/Components/Button/Button";
import { ElementContent } from "UIKit.lspkg/Scripts/Components/Content/ElementContent";
import { addContentToElement } from "UIKit.lspkg/Scripts/Components/Content/ElementContentFactory";

/** Citizen report categories. */
export type PinType = "standing water" | "no shade";

/*
 * "On my street": three invisible climate layers drawn at real scale around the user, plus citizen pins.
 * Every number here is a fictional sample for a demo. Nothing is measured, forecast or sent anywhere.
 * Units are cm. Street frame: origin on the floor under the user's eyes at entry, -z = where they looked, +x = right.
 */
export const SAMPLE_SURFACE_OPEN_C = 44;
export const SAMPLE_SURFACE_SHADE_C = 34;
export const SAMPLE_AQI = 160;
export const SAMPLE_FLOOD_DEPTH_CM = 35;

const ASSUMED_EYE_HEIGHT_CM = 150;
const PANEL_DISTANCE_CM = 150;
const PANEL_SIDE_CM = -30;
const PANEL_BELOW_EYE_CM = 45;
const HEAT_RADIUS_CM = 600;
const HEAT_TEXTURE_SIZE = 128;
/** If the heat field shows mirrored front-to-back on device, flip this (texture row origin differs). */
const HEAT_FLIP_V = false;
const SHADE_CORE_CM = 70;
const SHADE_EDGE_CM = 135;
const HAZE_MAX_QUADS = 300;
const FLOOR_TARGET_CM = 1200;
const FALLBACK_PIN_DISTANCE_CM = 150;
const PIN_HEIGHT_CM = 42;
const PIN_DROP_SECONDS = 0.45;
const REVEAL_SECONDS = 0.9;

/* Fictional shade/tree spots (street frame, cm). */
const SHADE_SPOTS: vec2[] = [new vec2(-230, -280), new vec2(260, -340), new vec2(40, -490)];
/* Open paving label spot, away from shade. */
const OPEN_SPOT = new vec2(130, -205);
/* Flood depth marker posts. */
const POSTS: vec2[] = [new vec2(-150, -230), new vec2(175, -250), new vec2(80, -420)];
/* The floor target is centered ahead so a ray toward its middle lands in front of the user. */
const FLOOR_TARGET_CENTER_Z = -300;

/* Display colours are bright: on an additive display dark reads as invisible. */
const WHITE = new vec4(1, 1, 1, 1);
const HEAT_TEXT = new vec4(1, 0.78, 0.5, 1);
const COOL_TEXT = new vec4(0.55, 1, 0.95, 1);
const AIR_TEXT = new vec4(1, 0.92, 0.72, 1);
const FLOOD_TEXT = new vec4(0.65, 0.92, 1, 1);
const SHARE_TEXT = new vec4(0.7, 1, 0.8, 1);
const WATER_PIN = new vec4(0.3, 0.78, 1, 1);
const SHADE_PIN = new vec4(1, 0.58, 0.2, 1);

const PIN_COLORS: { [type: string]: vec4 } = { "standing water": WATER_PIN, "no shade": SHADE_PIN };
const PIN_NAMES: { [type: string]: string } = { "standing water": "Standing water", "no shade": "No shade" };

interface Toggle { button: Button; label: ElementContent; }
interface PinDrop { head: SceneObject; rest: vec3; t: number; }

const easeOutBack = (k: number): number => {
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2);
};

const smoothstep = (edge0: number, edge1: number, x: number): number => {
  const k = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return k * k * (3 - 2 * k);
};

/** Tiny deterministic random so the haze looks the same every run (and in tests). */
const seeded = (seed: number): (() => number) => {
  let s = seed >>> 0;
  return (): number => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
};

@component
export class StreetLayers extends BaseScriptComponent {
  @input tabletop!: SceneObject;
  @input enterButton!: SceneObject;
  @input root!: SceneObject;
  @input cameraObject!: SceneObject;
  @input unlitMaterial!: Material;
  @input @allowUndefined font!: Font;

  private panel!: SceneObject;
  private heatLayer!: SceneObject;
  private heatDisc!: SceneObject;
  private airLayer!: SceneObject;
  private haze!: SceneObject;
  private floodLayer!: SceneObject;
  private floodPlane!: SceneObject;
  private pinsRoot!: SceneObject;
  private shareCard!: SceneObject;
  private shareText!: Text;
  private statusText!: Text;
  private toggles: { [name: string]: Toggle } = {};
  private whiteTexture: Texture | null = null;
  private sounds: { [name: string]: AudioComponent } = {};
  private pins: SceneObject[] = [];
  private drops: PinDrop[] = [];
  private pinType: PinType = "standing water";
  private pinSyncPending = false;
  private pendingHit: vec3 | null = null;
  private summary = "";
  private active = false;
  private built = false;
  private heat = false;
  private air = false;
  private flood = false;
  private heatReveal = REVEAL_SECONDS;
  private floodReveal = REVEAL_SECONDS;
  private airReveal = REVEAL_SECONDS;
  private tabletopScale = new vec3(1, 1, 1);
  private floorY = -ASSUMED_EYE_HEIGHT_CM;

  onAwake(): void {
    this.createEvent("OnStartEvent").bind(() => this.initialize());
    this.createEvent("UpdateEvent").bind(() => this.update());
  }

  /* ---------- public state, read by the LEAF scenario ---------- */

  get isActive(): boolean { return this.active; }
  get heatOn(): boolean { return this.heat; }
  get airOn(): boolean { return this.air; }
  get floodOn(): boolean { return this.flood; }
  get pinCount(): number { return this.pins.length; }
  get shareSummary(): string { return this.summary; }
  get currentPinType(): PinType { return this.pinType; }

  /** Drop a citizen pin. Without a position it lands on the floor 1.5 m ahead of where the user faced. */
  dropPin(type: PinType, worldPos?: vec3): void {
    if (!this.active) return;
    const rootTransform = this.root.getTransform();
    let local: vec3;
    if (worldPos) {
      local = rootTransform.getInvertedWorldTransform().multiplyPoint(worldPos);
    } else {
      const spread = ((this.pins.length % 3) - 1) * 28;
      local = new vec3(spread, 0, -FALLBACK_PIN_DISTANCE_CM - Math.floor(this.pins.length / 3) * 30);
    }
    local = new vec3(local.x, 0, local.z);

    const index = this.pins.length + 1;
    const pin = global.scene.createSceneObject("StreetPin" + index);
    pin.setParent(this.pinsRoot);
    pin.getTransform().setLocalPosition(local);
    const color = PIN_COLORS[type];

    const base = this.newBuilder();
    this.addDisc(base, 9, 24, 1.6);
    this.makeVisual(pin, "PinBase", base, new vec4(color.x, color.y, color.z, 0.45), null, true);

    const stem = this.newBuilder();
    this.addBox(stem, new vec3(0, PIN_HEIGHT_CM / 2, 0), new vec3(1.4, PIN_HEIGHT_CM, 1.4));
    this.makeVisual(pin, "PinStem", stem, new vec4(0.92, 0.95, 1, 1), null, false);

    const head = global.scene.createSceneObject("PinHead");
    head.setParent(pin);
    const headMesh = this.newBuilder();
    this.addOctahedron(headMesh, 6.5);
    this.makeVisual(head, "PinHeadMesh", headMesh, color, null, false);
    const rest = new vec3(0, PIN_HEIGHT_CM + 6, 0);
    head.getTransform().setLocalPosition(rest.add(new vec3(0, 40, 0)));
    this.drops.push({ head, rest, t: 0 });

    const label = this.makeText(pin, "PinLabel", PIN_NAMES[type] + " · #" + index, 110, color);
    label.getSceneObject().getTransform().setLocalPosition(new vec3(0, PIN_HEIGHT_CM + 20, 0));
    this.faceUser(label.getSceneObject(), local, 1.4);

    this.pins.push(pin);
    this.statusText.text = "Pinned: " + PIN_NAMES[type].toLowerCase() + " · " + this.pins.length;
    this.shareCard.enabled = false;
    this.play("confirm");
  }

  /* ---------- setup ---------- */

  private initialize(): void {
    this.tabletopScale = this.tabletop.getTransform().getLocalScale();
    this.makeButton(this.enterButton, "Walk my street", 26, () => this.enter());
    this.root.enabled = true;
    this.whiteTexture = this.makeSolidTexture();
    this.buildPanel();
    this.buildHeat();
    this.buildAir();
    this.buildFlood();
    this.buildFloorTarget();
    this.pinsRoot = this.child(this.root, "StreetPins");
    this.ensureListener();
    this.addSound("hover", requireAsset("./GeneratedSFX/hover.wav"), this.panel, 0.35);
    this.addSound("confirm", requireAsset("./GeneratedSFX/confirm.wav"), this.panel, 0.6);
    this.built = true;
    this.root.enabled = false;
  }

  private buildPanel(): void {
    this.panel = this.child(this.root, "StreetPanel");
    // Panel sits to the left and turns toward the eyes, so the street ahead stays clear.
    this.panel.getTransform().setLocalPosition(
      new vec3(PANEL_SIDE_CM, ASSUMED_EYE_HEIGHT_CM - PANEL_BELOW_EYE_CM, -PANEL_DISTANCE_CM));
    const flatDistance = Math.sqrt(PANEL_SIDE_CM * PANEL_SIDE_CM + PANEL_DISTANCE_CM * PANEL_DISTANCE_CM);
    const yaw = quat.angleAxis(Math.atan2(-PANEL_SIDE_CM, PANEL_DISTANCE_CM), vec3.up());
    const tilt = quat.angleAxis(-Math.atan2(PANEL_BELOW_EYE_CM, flatDistance), vec3.right());
    this.panel.getTransform().setLocalRotation(yaw.multiply(tilt));
    this.panel.getTransform().setLocalScale(new vec3(0.8, 0.8, 0.8));

    const title = this.makeText(this.panel, "StreetTitle", "On my street · sample data", 130, WHITE);
    title.getSceneObject().getTransform().setLocalPosition(new vec3(0, 31, 0));

    this.toggles.heat = this.makeToggle("StreetHeat", "Heat", 22, new vec3(-26, 19, 0), (on) => this.setHeat(on));
    this.toggles.air = this.makeToggle("StreetAir", "Air", 22, new vec3(0, 19, 0), (on) => this.setAir(on));
    this.toggles.flood = this.makeToggle("StreetFlood", "Flood", 22, new vec3(26, 19, 0), (on) => this.setFlood(on));
    this.toggles.water = this.makeToggle("StreetPinWater", "Pin: standing water", 33, new vec3(-17, 7, 0),
      (on) => this.choosePin("standing water", on));
    this.toggles.shade = this.makeToggle("StreetPinShade", "Pin: no shade", 26, new vec3(19, 7, 0),
      (on) => this.choosePin("no shade", on));

    const share = this.child(this.panel, "StreetShare");
    share.getTransform().setLocalPosition(new vec3(-11, -5, 0));
    this.makeButton(share, "Share to city map", 31, () => this.share());
    const back = this.child(this.panel, "StreetBack");
    back.getTransform().setLocalPosition(new vec3(22, -5, 0));
    this.makeButton(back, "Back", 17, () => this.exit());

    this.statusText = this.makeText(this.panel, "StreetStatus", "Pinch the ground to drop a pin", 110, WHITE);
    this.statusText.getSceneObject().getTransform().setLocalPosition(new vec3(0, -16, 0));

    this.shareCard = this.child(this.panel, "StreetShareCard");
    this.shareCard.getTransform().setLocalPosition(new vec3(0, -28, 0.5));
    const card = this.newBuilder();
    this.addQuadXY(card, 46, 13);
    this.makeVisual(this.shareCard, "ShareCardPlate", card, new vec4(0.2, 0.55, 0.45, 0.35), null, true);
    this.shareText = this.makeText(this.shareCard, "StreetShareText", "", 110, SHARE_TEXT);
    this.shareText.getSceneObject().getTransform().setLocalPosition(new vec3(0, 0, 0.4));
    this.shareCard.enabled = false;
  }

  /** Heat: a 6 m ground disc textured with a fictional surface-temperature field. */
  private buildHeat(): void {
    this.heatLayer = this.child(this.root, "StreetHeatLayer");
    this.heatDisc = this.child(this.heatLayer, "HeatDisc");
    const disc = this.newBuilder();
    this.addDisc(disc, HEAT_RADIUS_CM, 96, 1.0);
    // Base colour stays warm so the layer still reads as heat if the texture cannot be applied.
    this.makeVisual(this.heatDisc, "HeatDiscMesh", disc, new vec4(1, 1, 1, 0.85), this.makeHeatTexture(), true);

    const title = this.makeText(this.heatLayer, "HeatLabel", "Sample surface temp · fictional", 130, HEAT_TEXT);
    title.getSceneObject().getTransform().setLocalPosition(new vec3(25, 55, -300));
    this.faceUser(title.getSceneObject(), new vec3(-95, 0, -230), 1.5);

    SHADE_SPOTS.forEach((spot, i) => {
      const label = this.makeText(this.heatLayer, "ShadeLabel" + i, "Shade · " + SAMPLE_SURFACE_SHADE_C + "°C", 130,
        COOL_TEXT);
      label.getSceneObject().getTransform().setLocalPosition(new vec3(spot.x, 30, spot.y));
      this.faceUser(label.getSceneObject(), new vec3(spot.x, 0, spot.y), 1.8);
    });
    const open = this.makeText(this.heatLayer, "OpenLabel", "Open paving · " + SAMPLE_SURFACE_OPEN_C + "°C", 130,
      HEAT_TEXT);
    open.getSceneObject().getTransform().setLocalPosition(new vec3(OPEN_SPOT.x, 30, OPEN_SPOT.y));
    this.faceUser(open.getSceneObject(), new vec3(OPEN_SPOT.x, 0, OPEN_SPOT.y), 1.6);
    this.heatLayer.enabled = false;
  }

  /** Air: ~300 translucent motes (one mesh) drifting around the user; density from the sample AQI. */
  private buildAir(): void {
    this.airLayer = this.child(this.root, "StreetAirLayer");
    this.haze = this.child(this.airLayer, "StreetHaze");
    const density = Math.min(1, SAMPLE_AQI / 160);
    const count = Math.max(40, Math.round(HAZE_MAX_QUADS * density));
    const alpha = Math.min(0.34, 0.1 + (SAMPLE_AQI / 300) * 0.24);
    const random = seeded(160);
    const haze = this.newBuilder();
    for (let i = 0; i < count; i++) {
      const angle = random() * Math.PI * 2;
      const radius = 55 + Math.sqrt(random()) * 420;
      const center = new vec3(Math.sin(angle) * radius, 15 + random() * 245, Math.cos(angle) * radius);
      const size = 12 + random() * 16;
      // Two crossed quads per mote so it reads from any side without per-frame billboarding.
      const spin = random() * Math.PI;
      this.addMote(haze, center, size, spin);
      this.addMote(haze, center, size, spin + Math.PI / 2);
    }
    this.makeVisual(this.haze, "HazeMesh", haze, new vec4(0.92, 0.86, 0.74, alpha), this.makeSoftDotTexture(), true);

    const label = this.makeText(this.airLayer, "AirLabel", "Sample AQI " + SAMPLE_AQI + " · fictional", 130, AIR_TEXT);
    label.getSceneObject().getTransform().setLocalPosition(new vec3(70, 178, -190));
    this.faceUser(label.getSceneObject(), new vec3(70, 0, -190), 1.3);
    this.airLayer.enabled = false;
  }

  /** Flood: depth posts with a bright band at the sample depth, and a faint water sheet at that height. */
  private buildFlood(): void {
    this.floodLayer = this.child(this.root, "StreetFloodLayer");
    this.floodPlane = this.child(this.floodLayer, "FloodPlane");
    this.floodPlane.getTransform().setLocalPosition(new vec3(0, SAMPLE_FLOOD_DEPTH_CM, 0));
    const sheet = this.newBuilder();
    this.addDisc(sheet, 500, 72, 0);
    this.makeVisual(this.floodPlane, "FloodSheet", sheet, new vec4(0.35, 0.7, 1, 0.16), null, true);

    POSTS.forEach((spot, i) => {
      const post = this.child(this.floodLayer, "FloodPost" + i);
      post.getTransform().setLocalPosition(new vec3(spot.x, 0, spot.y));
      const pole = this.newBuilder();
      this.addBox(pole, new vec3(0, 60, 0), new vec3(4, 120, 4));
      for (let tick = 10; tick <= 110; tick += 10) {
        this.addBox(pole, new vec3(0, tick, 2.4), new vec3(tick % 50 === 0 ? 7 : 4.5, 0.8, 0.8));
      }
      this.makeVisual(post, "PostMesh", pole, new vec4(0.85, 0.9, 0.95, 1), null, false);
      const band = this.newBuilder();
      this.addBox(band, new vec3(0, SAMPLE_FLOOD_DEPTH_CM, 0), new vec3(9, 3.5, 9));
      this.makeVisual(post, "DepthBand", band, new vec4(0.35, 0.95, 1, 1), null, false);
      const label = this.makeText(post, "FloodLabel" + i, "Sample flood depth " + SAMPLE_FLOOD_DEPTH_CM + " cm", 130,
        FLOOD_TEXT);
      label.getSceneObject().getTransform().setLocalPosition(new vec3(0, 135, 0));
      this.faceUser(label.getSceneObject(), new vec3(spot.x, 0, spot.y), 1.5);
    });
    this.floodLayer.enabled = false;
  }

  /** One large invisible floor target: a pinch on the ground drops a pin where the ray hit. */
  private buildFloorTarget(): void {
    const floor = this.child(this.root, "StreetFloor");
    floor.getTransform().setLocalPosition(new vec3(0, -0.5, FLOOR_TARGET_CENTER_Z));
    const collider = floor.createComponent("Physics.ColliderComponent");
    const shape = Shape.createBoxShape();
    shape.size = new vec3(FLOOR_TARGET_CM, 1, FLOOR_TARGET_CM);
    collider.shape = shape;
    const interactable = floor.createComponent(Interactable.getTypeName()) as Interactable;
    interactable.allowMultipleInteractors = false;
    const removeStart = interactable.onTriggerStart.add((event: InteractorEvent) => {
      this.pendingHit = this.hitOf(event);
    });
    const removeEnd = interactable.onTriggerEnd.add((event: InteractorEvent) => {
      const hit = this.hitOf(event) || this.pendingHit;
      this.pendingHit = null;
      this.dropPin(this.pinType, hit || undefined);
    });
    this.createEvent("OnDestroyEvent").bind(() => {
      removeStart();
      removeEnd();
    });
  }

  private hitOf(event: InteractorEvent): vec3 | null {
    try {
      const interactor = event.interactor;
      if (interactor && interactor.targetHitPosition) return interactor.targetHitPosition;
      if (interactor && interactor.targetHitInfo && interactor.targetHitInfo.hit) {
        return interactor.targetHitInfo.hit.position;
      }
    } catch (error) {
      // Some interactors (tests, mobile) carry no hit: fall back to the default spot.
    }
    return null;
  }

  /* ---------- flow ---------- */

  private enter(): void {
    if (!this.built || this.active) return;
    const cameraTransform = this.cameraObject.getTransform();
    const eye = cameraTransform.getWorldPosition();
    const look = cameraTransform.getWorldRotation().multiplyVec3(new vec3(0, 0, -1));
    let flat = new vec3(look.x, 0, look.z);
    flat = flat.length > 0.01 ? flat.normalize() : new vec3(0, 0, -1);
    this.floorY = eye.y - ASSUMED_EYE_HEIGHT_CM;

    const rootTransform = this.root.getTransform();
    rootTransform.setWorldPosition(new vec3(eye.x, this.floorY, eye.z));
    rootTransform.setWorldRotation(quat.angleAxis(Math.atan2(-flat.x, -flat.z), vec3.up()));
    rootTransform.setWorldScale(vec3.one());

    for (const pin of this.pins) pin.destroy();
    this.pins = [];
    this.drops = [];
    this.summary = "";
    this.shareCard.enabled = false;
    this.statusText.text = "Pinch the ground to drop a pin";

    this.tabletop.enabled = false;
    this.root.enabled = true;
    // Defaults on entry: heat on, air and flood off, standing-water pins. Buttons are synced while
    // inactive so their change events are ignored; the layers are then applied directly.
    this.active = false;
    this.setLayerButton("heat", true);
    this.setLayerButton("air", false);
    this.setLayerButton("flood", false);
    this.pinType = "standing water";
    this.syncPinButtons();
    this.active = true;
    this.heat = false;
    this.air = false;
    this.flood = false;
    this.heatLayer.enabled = false;
    this.airLayer.enabled = false;
    this.floodLayer.enabled = false;
    this.setHeat(true);
  }

  private exit(): void {
    for (const name in this.sounds) if (this.sounds[name].isPlaying()) this.sounds[name].stop(false);
    this.active = false;
    this.root.enabled = false;
    this.tabletop.getTransform().setLocalScale(this.tabletopScale);
    this.tabletop.enabled = true;
  }

  private setHeat(on: boolean): void {
    if (on === this.heat && this.heatLayer.enabled === on) return;
    this.heat = on;
    this.heatLayer.enabled = on;
    if (on) this.heatReveal = 0;
    this.play("hover");
  }

  private setAir(on: boolean): void {
    if (on === this.air && this.airLayer.enabled === on) return;
    this.air = on;
    this.airLayer.enabled = on;
    if (on) this.airReveal = 0;
    this.play("hover");
  }

  private setFlood(on: boolean): void {
    if (on === this.flood && this.floodLayer.enabled === on) return;
    this.flood = on;
    this.floodLayer.enabled = on;
    if (on) this.floodReveal = 0;
    this.play("hover");
  }

  /** Pin type buttons act as a pair: picking one releases the other; the chosen one cannot be switched off. */
  private choosePin(type: PinType, on: boolean): void {
    if (on && this.pinType !== type) {
      this.pinType = type;
      this.play("hover");
    }
    this.pinSyncPending = true;
  }

  private syncPinButtons(): void {
    this.pinSyncPending = false;
    this.toggles.water.button.isOn = this.pinType === "standing water";
    this.toggles.shade.button.isOn = this.pinType === "no shade";
    this.statusText.text = this.pins.length === 0
      ? "Pinch the ground to drop a pin"
      : "Pins: " + this.pins.length + " · next: " + PIN_NAMES[this.pinType].toLowerCase();
  }

  private setLayerButton(name: string, on: boolean): void {
    const toggle = this.toggles[name];
    if (toggle && toggle.button.isOn !== on) toggle.button.isOn = on;
  }

  private share(): void {
    if (!this.active) return;
    const n = this.pins.length;
    this.summary = n === 0
      ? "No reports yet\npinch the ground first"
      : n + (n === 1 ? " report" : " reports") + " ready\nsimulated, not sent";
    this.shareText.text = this.summary;
    this.shareCard.enabled = true;
    this.play("confirm");
  }

  /* ---------- per-frame ---------- */

  private update(): void {
    if (!this.active) return;
    const dt = getDeltaTime();
    if (this.pinSyncPending) this.syncPinButtons();
    const t = getTime();

    if (this.heatReveal < REVEAL_SECONDS) {
      this.heatReveal = Math.min(REVEAL_SECONDS, this.heatReveal + dt);
      const k = 1 - Math.pow(1 - this.heatReveal / REVEAL_SECONDS, 3);
      const s = Math.max(0.03, k);
      this.heatDisc.getTransform().setLocalScale(new vec3(s, 1, s));
    }
    if (this.floodReveal < REVEAL_SECONDS) {
      this.floodReveal = Math.min(REVEAL_SECONDS, this.floodReveal + dt);
      const k = 1 - Math.pow(1 - this.floodReveal / REVEAL_SECONDS, 3);
      // The water sheet rises from the floor to the sample depth.
      this.floodPlane.getTransform().setLocalPosition(new vec3(0, Math.max(0.5, SAMPLE_FLOOD_DEPTH_CM * k), 0));
    }
    if (this.air) {
      const hazeTransform = this.haze.getTransform();
      hazeTransform.setLocalRotation(quat.angleAxis(t * 0.045, vec3.up()));
      let s = 1;
      if (this.airReveal < REVEAL_SECONDS) {
        this.airReveal = Math.min(REVEAL_SECONDS, this.airReveal + dt);
        s = Math.max(0.05, 1 - Math.pow(1 - this.airReveal / REVEAL_SECONDS, 3));
      }
      hazeTransform.setLocalPosition(new vec3(0, Math.sin(t * 0.35) * 6, 0));
      hazeTransform.setLocalScale(new vec3(s, 1, s));
    }
    for (const drop of this.drops) {
      drop.t = Math.min(PIN_DROP_SECONDS, drop.t + dt);
      const k = easeOutBack(drop.t / PIN_DROP_SECONDS);
      drop.head.getTransform().setLocalPosition(drop.rest.add(new vec3(0, 40 * (1 - k), 0)));
    }
    this.drops = this.drops.filter((drop) => drop.t < PIN_DROP_SECONDS);
  }

  /* ---------- UI helpers ---------- */

  private makeButton(host: SceneObject, text: string, width: number, onRelease: () => void): ElementContent {
    if (!host) throw new Error("Missing button host for " + text);
    const button = host.createComponent(Button.getTypeName()) as Button;
    button.setVariant({ theme: "System3", shape: "Rectangle", style: "Primary" });
    button.size = new vec3(width, 9, 0.8);
    button.initialize();
    const label = addContentToElement(host, { text, textSize: 110 });
    const remove = button.onTriggerUp.add(() => onRelease());
    this.createEvent("OnDestroyEvent").bind(remove);
    return label;
  }

  private makeToggle(name: string, text: string, width: number, position: vec3,
    onChange: (on: boolean) => void): Toggle {
    const host = this.child(this.panel, name);
    host.getTransform().setLocalPosition(position);
    const button = host.createComponent(Button.getTypeName()) as Button;
    button.setVariant({ theme: "System3", shape: "Rectangle", style: "Primary" });
    button.setIsToggleable(true);
    button.size = new vec3(width, 9, 0.8);
    button.initialize();
    const label = addContentToElement(host, { text, textSize: 110 });
    const remove = button.onValueChange.add((value: number) => {
      if (this.active) onChange(value === 1);
    });
    this.createEvent("OnDestroyEvent").bind(remove);
    return { button, label };
  }

  private makeText(parent: SceneObject, name: string, value: string, size: number, color: vec4): Text {
    const holder = this.child(parent, name);
    const text = holder.createComponent("Component.Text");
    if (this.font) text.font = this.font;
    text.text = value;
    text.size = size;
    text.horizontalAlignment = HorizontalAlignment.Center;
    text.verticalAlignment = VerticalAlignment.Center;
    text.textFill.color = color;
    return text;
  }

  /** Turn a label (front = +z) to face the user at the street origin, and scale it for distance. */
  private faceUser(object: SceneObject, groundPos: vec3, scale: number): void {
    const transform = object.getTransform();
    transform.setLocalRotation(quat.angleAxis(Math.atan2(-groundPos.x, -groundPos.z), vec3.up()));
    transform.setLocalScale(new vec3(scale, scale, scale));
  }

  private child(parent: SceneObject, name: string): SceneObject {
    const object = global.scene.createSceneObject(name);
    object.setParent(parent);
    return object;
  }

  /* ---------- audio ---------- */

  private ensureListener(): void {
    try {
      if (!this.cameraObject.getComponent("Component.AudioListenerComponent")) {
        this.cameraObject.createComponent("Component.AudioListenerComponent");
      }
    } catch (error) {
      print("[StreetLayers] audio listener unavailable (" + error + ")");
    }
  }

  private addSound(name: string, clip: Asset, owner: SceneObject, volume: number): void {
    try {
      const audio = owner.createComponent("Component.AudioComponent") as AudioComponent;
      audio.audioTrack = clip as AudioTrackAsset;
      audio.volume = volume;
      this.sounds[name] = audio;
    } catch (error) {
      print("[StreetLayers] sound " + name + " unavailable (" + error + ")");
    }
  }

  private play(name: string): void {
    const audio = this.sounds[name];
    if (!audio || !this.active) return;
    if (audio.isPlaying()) audio.stop(false);
    audio.play(1);
  }

  /* ---------- textures ---------- */

  /** Fictional surface-temperature field: hot open paving, cool circles under three shade spots, soft edge. */
  private makeHeatTexture(): Texture | null {
    try {
      const size = HEAT_TEXTURE_SIZE;
      const texture = ProceduralTextureProvider.createWithFormat(size, size, TextureFormat.RGBA8Unorm);
      const data = new Uint8Array(size * size * 4);
      const cool = new vec3(0.12, 0.88, 0.82);
      const warm = new vec3(1, 0.78, 0.22);
      const hot = new vec3(1, 0.3, 0.1);
      for (let row = 0; row < size; row++) {
        const v = (row + 0.5) / size;
        const z = ((HEAT_FLIP_V ? 1 - v : v) * 2 - 1) * HEAT_RADIUS_CM;
        for (let col = 0; col < size; col++) {
          const x = (((col + 0.5) / size) * 2 - 1) * HEAT_RADIUS_CM;
          const r = Math.sqrt(x * x + z * z) / HEAT_RADIUS_CM;
          let temp = SAMPLE_SURFACE_OPEN_C + 1.3 * Math.sin(x * 0.012 + 0.7) * Math.cos(z * 0.009 - 0.4);
          for (const spot of SHADE_SPOTS) {
            const d = Math.sqrt((x - spot.x) * (x - spot.x) + (z - spot.y) * (z - spot.y));
            const shade = 1 - smoothstep(SHADE_CORE_CM, SHADE_EDGE_CM, d);
            temp -= (SAMPLE_SURFACE_OPEN_C - SAMPLE_SURFACE_SHADE_C + 1.3) * shade;
          }
          temp = Math.max(SAMPLE_SURFACE_SHADE_C, Math.min(SAMPLE_SURFACE_OPEN_C + 1, temp));
          const k = (temp - SAMPLE_SURFACE_SHADE_C) / (SAMPLE_SURFACE_OPEN_C - SAMPLE_SURFACE_SHADE_C);
          const c = k < 0.5
            ? cool.add(warm.sub(cool).uniformScale(k / 0.5))
            : warm.add(hot.sub(warm).uniformScale(Math.min(1, (k - 0.5) / 0.5)));
          const alpha = r >= 1 ? 0 : 0.36 * (1 - smoothstep(0.78, 1, r)) * (0.85 + 0.15 * (1 - k));
          const i = (row * size + col) * 4;
          data[i] = Math.round(c.x * 255);
          data[i + 1] = Math.round(c.y * 255);
          data[i + 2] = Math.round(c.z * 255);
          data[i + 3] = Math.round(alpha * 255);
        }
      }
      (texture.control as ProceduralTextureProvider).setPixels(0, 0, size, size, data);
      return texture;
    } catch (error) {
      print("[StreetLayers] heat texture unavailable (" + error + ")");
      return null;
    }
  }

  /** Soft round puff (white, gaussian alpha) so haze motes read as particles, not cards. */
  private makeSoftDotTexture(): Texture | null {
    try {
      const size = 32;
      const texture = ProceduralTextureProvider.createWithFormat(size, size, TextureFormat.RGBA8Unorm);
      const data = new Uint8Array(size * size * 4);
      for (let row = 0; row < size; row++) {
        for (let col = 0; col < size; col++) {
          const dx = (col + 0.5) / size * 2 - 1;
          const dy = (row + 0.5) / size * 2 - 1;
          const r2 = dx * dx + dy * dy;
          const i = (row * size + col) * 4;
          data[i] = 255; data[i + 1] = 255; data[i + 2] = 255;
          data[i + 3] = Math.round(255 * Math.max(0, Math.exp(-r2 * 3.2) - 0.04));
        }
      }
      (texture.control as ProceduralTextureProvider).setPixels(0, 0, size, size, data);
      return texture;
    } catch (error) {
      return null;
    }
  }

  private makeSolidTexture(): Texture | null {
    try {
      const texture = ProceduralTextureProvider.createWithFormat(4, 4, TextureFormat.RGBA8Unorm);
      const data = new Uint8Array(4 * 4 * 4);
      data.fill(255);
      (texture.control as ProceduralTextureProvider).setPixels(0, 0, 4, 4, data);
      return texture;
    } catch (error) {
      return null;
    }
  }

  /* ---------- meshes ---------- */

  private newBuilder(): MeshBuilder {
    const builder = new MeshBuilder([
      { name: "position", components: 3 },
      { name: "normal", components: 3, normalized: true },
      { name: "texture0", components: 2 },
    ]);
    builder.topology = MeshTopology.Triangles;
    builder.indexType = MeshIndexType.UInt16;
    return builder;
  }

  private makeVisual(parent: SceneObject, name: string, builder: MeshBuilder, color: vec4, texture: Texture | null,
    translucent: boolean): SceneObject {
    builder.updateMesh();
    const holder = this.child(parent, name);
    const visual = holder.createComponent("Component.RenderMeshVisual");
    visual.mesh = builder.getMesh();
    const material = this.unlitMaterial.clone();
    const pass = material.mainPass;
    pass.baseColor = color;
    try {
      const tex = texture || this.whiteTexture;
      if (tex) pass.baseTex = tex;
    } catch (error) {
      // Material without a base texture slot: the flat colour still shows.
    }
    try {
      // Straight alpha: the template material is premultiplied, which would make every tint near-opaque.
      pass.blendMode = BlendMode.Normal;
      pass.twoSided = true;
      if (translucent) pass.depthWrite = false;
    } catch (error) {
      // Keep material defaults.
    }
    visual.mainMaterial = material;
    return holder;
  }

  private pushQuad(builder: MeshBuilder, a: vec3, b: vec3, c: vec3, d: vec3, n: vec3): void {
    const start = builder.getVerticesCount();
    builder.appendVerticesInterleaved([
      a.x, a.y, a.z, n.x, n.y, n.z, 0, 0,
      b.x, b.y, b.z, n.x, n.y, n.z, 1, 0,
      c.x, c.y, c.z, n.x, n.y, n.z, 1, 1,
      d.x, d.y, d.z, n.x, n.y, n.z, 0, 1,
    ]);
    builder.appendIndices([start, start + 1, start + 2, start, start + 2, start + 3]);
  }

  /** Flat disc on the XZ plane at height y, facing up, UVs spanning its bounding square. */
  private addDisc(builder: MeshBuilder, radius: number, segments: number, y: number): void {
    const start = builder.getVerticesCount();
    const verts: number[] = [0, y, 0, 0, 1, 0, 0.5, 0.5];
    for (let i = 0; i <= segments; i++) {
      const a = (i / segments) * Math.PI * 2;
      const x = Math.cos(a) * radius;
      const z = Math.sin(a) * radius;
      verts.push(x, y, z, 0, 1, 0, (x / radius + 1) / 2, (z / radius + 1) / 2);
    }
    builder.appendVerticesInterleaved(verts);
    const indices: number[] = [];
    // Counter-clockwise seen from above (+y).
    for (let i = 1; i <= segments; i++) indices.push(start, start + i + 1, start + i);
    builder.appendIndices(indices);
  }

  private addBox(builder: MeshBuilder, center: vec3, size: vec3): void {
    const hx = size.x / 2;
    const hy = size.y / 2;
    const hz = size.z / 2;
    const p = (x: number, y: number, z: number): vec3 => new vec3(center.x + x * hx, center.y + y * hy, center.z + z * hz);
    this.pushQuad(builder, p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1), new vec3(0, 0, 1));
    this.pushQuad(builder, p(1, -1, -1), p(-1, -1, -1), p(-1, 1, -1), p(1, 1, -1), new vec3(0, 0, -1));
    this.pushQuad(builder, p(1, -1, 1), p(1, -1, -1), p(1, 1, -1), p(1, 1, 1), new vec3(1, 0, 0));
    this.pushQuad(builder, p(-1, -1, -1), p(-1, -1, 1), p(-1, 1, 1), p(-1, 1, -1), new vec3(-1, 0, 0));
    this.pushQuad(builder, p(-1, 1, 1), p(1, 1, 1), p(1, 1, -1), p(-1, 1, -1), new vec3(0, 1, 0));
    this.pushQuad(builder, p(-1, -1, -1), p(1, -1, -1), p(1, -1, 1), p(-1, -1, 1), new vec3(0, -1, 0));
  }

  private addQuadXY(builder: MeshBuilder, width: number, height: number): void {
    const w = width / 2;
    const h = height / 2;
    this.pushQuad(builder, new vec3(-w, -h, 0), new vec3(w, -h, 0), new vec3(w, h, 0), new vec3(-w, h, 0),
      new vec3(0, 0, 1));
  }

  /** A vertical square mote rotated `spin` around Y. */
  private addMote(builder: MeshBuilder, center: vec3, size: number, spin: number): void {
    const h = size / 2;
    const dx = Math.cos(spin) * h;
    const dz = Math.sin(spin) * h;
    const n = new vec3(-Math.sin(spin), 0, Math.cos(spin));
    this.pushQuad(builder,
      new vec3(center.x - dx, center.y - h, center.z - dz),
      new vec3(center.x + dx, center.y - h, center.z + dz),
      new vec3(center.x + dx, center.y + h, center.z + dz),
      new vec3(center.x - dx, center.y + h, center.z - dz), n);
  }

  /** Diamond pin head. */
  private addOctahedron(builder: MeshBuilder, r: number): void {
    const top = new vec3(0, r * 1.3, 0);
    const bottom = new vec3(0, -r * 1.3, 0);
    const ring = [new vec3(r, 0, 0), new vec3(0, 0, -r), new vec3(-r, 0, 0), new vec3(0, 0, r)];
    for (let i = 0; i < 4; i++) {
      const a = ring[i];
      const b = ring[(i + 1) % 4];
      this.pushTriangle(builder, a, b, top);
      this.pushTriangle(builder, b, a, bottom);
    }
  }

  private pushTriangle(builder: MeshBuilder, a: vec3, b: vec3, c: vec3): void {
    const n = b.sub(a).cross(c.sub(a)).normalize();
    const start = builder.getVerticesCount();
    builder.appendVerticesInterleaved([
      a.x, a.y, a.z, n.x, n.y, n.z, 0, 0,
      b.x, b.y, b.z, n.x, n.y, n.z, 1, 0,
      c.x, c.y, c.z, n.x, n.y, n.z, 0.5, 1,
    ]);
    builder.appendIndices([start, start + 1, start + 2]);
  }
}
