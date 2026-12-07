// Generate the drill's sound cues with CLAD's build-sfx engine (local synthesis, no network).
// Run from the worktree root: node prototype/make_sfx.js
const path = require("path");
const fs = require("fs");
const ENGINE = path.join(process.env.HOME, ".codex/plugins/cache/ls-extensions/ls-clad/1.1.0/skills/build-sfx/tools");
const audio = require(ENGINE);
const OUT = path.resolve(__dirname, "../Where the Water Reaches/Assets/GeneratedSFX");
fs.mkdirSync(OUT, { recursive: true });
const p = audio.sfx_presets;
const write = (buf, name) => {
  audio.mix_bus.masterChain(buf, { normalize: "peak" });
  audio.WavBuilder.write(buf, path.join(OUT, name + ".wav"));
  console.log(name, fs.statSync(path.join(OUT, name + ".wav")).size);
};
const toMono = (b) => (b.left ? (() => { const m = new Float32Array(b.left.length); for (let i = 0; i < m.length; i++) m[i] = 0.5 * (b.left[i] + b.right[i]); return m; })() : b);

// Water swell: low-passed rain wash with a slow fade, plus a soft low riser underneath (4 s, matches the rise).
const wash = toMono(audio.granular.rainTexture(4.2, 0.9, { seed: 7 }));
audio.lowPass2(wash, 1400, 0.707);
const rise = toMono(p.riser({ duration: 4.2, seed: 3 }));
audio.lowPass2(rise, 900, 0.707);
const swell = new Float32Array(wash.length);
for (let i = 0; i < swell.length; i++) {
  const t = i / swell.length;
  const env = Math.min(1, t / 0.15) * Math.min(1, (1 - t) / 0.25);
  swell[i] = env * (0.8 * wash[i] + 0.35 * (rise[i] || 0));
}
write(swell, "water_rise");
write(toMono(p.impact({ material: "wood", size: 0.35, seed: 11 })), "place");
write(toMono(p.waterDrop({ pitch: -5, seed: 5 })), "flooded");
write(toMono(p.uiSuccess({ seed: 21 })), "ready");

// ---- Visual-upgrade cues (hover, grab, soft confirm, finale, ambience) ----
const SR = audio.SAMPLE_RATE || 44100;
const v = audio.synth_voices;
const mono = (len) => new Float32Array(Math.floor(len * SR));
write(toMono(p.uiHover({ seed: 4 })), "hover");
write(toMono(p.uiClick({ character: "soft", seed: 9 })), "grab");
// Soft confirm: a wood-block tick (520 Hz triangle, ~0.09 s) under a quiet bell.
{
  const out = mono(1.4);
  const block = audio.triangle(520, 0.12, 0.9);
  audio.adsrExp(block, 0.001, 0.03, 0, 0.09, 4);
  audio.addInto(out, block, 0, 0.7);
  audio.addInto(out, toMono(v.bell(84, 0.3, 70, 240)), Math.floor(0.01 * SR), 0.35);
  audio.fadeOut(out, 0.2);
  write(out, "confirm");
}
// Finale: four bells about 0.28 s apart on a rising tone, then a long ring.
{
  const notes = [72, 76, 79, 84];
  const out = mono(0.28 * notes.length + 2.4);
  notes.forEach((midi, i) => audio.addInto(out, toMono(v.bell(midi, 0.5, 90 + i * 8, 240)), Math.floor(i * 0.28 * SR), 0.5 + i * 0.08));
  audio.addInto(out, toMono(p.sparkle({ duration: 1.4, seed: 8 })), Math.floor(0.84 * SR), 0.35);
  audio.fadeOut(out, 0.4);
  write(out, "finale");
}
// Ambient bed: steady soft rain, low-passed, with matched ends so it loops cleanly.
{
  const rain = toMono(audio.granular.rainTexture(12, 0.55, { seed: 31 }));
  audio.lowPass2(rain, 2200, 0.707);
  const fade = Math.floor(0.8 * SR);
  for (let i = 0; i < fade; i++) {
    const k = i / fade;
    rain[i] = rain[i] * k + rain[rain.length - fade + i] * (1 - k);
  }
  write(rain.subarray(0, rain.length - fade), "rain_bed");
}
