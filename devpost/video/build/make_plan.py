"""Builds stage/plan.json, stage/mix.wav and ../captions.srt for the Waterline film."""
import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal
from scipy.ndimage import maximum_filter1d

DUR = 152.0
A, C, G, Wt = [255, 179, 71], [95, 227, 255], [140, 245, 168], [242, 247, 249]
ROOM = "LENS STUDIO PREVIEW · SPECS 27 · EVENING ROOM"; OUTD = "LENS STUDIO PREVIEW · SPECS 27 · EVENING OUTDOOR"
v = lambda t0, t1, src, i, use=None, **k: dict(t0=t0, t1=t1, kind="video", src=src, **{"in": i}, **({"use": use} if use else {}), **k)
shots = [
    dict(t0=0, t1=1, kind="none"),
    v(1, 18, "H01.mp4", 1.0, slug=ROOM),
    v(18, 32, "H02.mp4", 0.0, slug=ROOM),
    v(32, 39, "H02.mp4", 14.0, use=4.0, slug=ROOM),
    v(39, 45, "H03.mp4", 0.0, slug=ROOM),
    v(45, 51, "H04.mp4", 0.0, use=0.4, push=0.04, slug=ROOM),
    v(51, 67, "H04.mp4", 0.4, slug=ROOM),
    v(67, 72, "H04.mp4", 16.3, use=0.4, push=0.04, slug=ROOM),
    v(72, 90, "H05.mp4", 0.0, slug=ROOM),
    dict(t0=90, t1=97, kind="still", src="complete.png", slug=ROOM),
    v(97, 104, "T1.mp4", 0.0, slug=OUTD),
    v(104, 111, "T2.mp4", 0.0, slug=OUTD),
    v(111, 118, "T2.mp4", 10.5, slug=OUTD),
    v(118, 125, "T3.mp4", 1.0, slug=OUTD),
    dict(t0=125, t1=139, kind="none"),
    v(139, 146, "H06.mp4", 0.0, slug=ROOM),
    dict(t0=146, t1=152, kind="none"),
]
num = lambda t, val, unit, color, tags, **k: dict(type="num", t=t, val=val, unit=unit, color=color, tags=tags, **k)
txt = lambda t, lines, **k: dict(type="text", t=t, lines=lines, **k)
cards = [
    num([1.3, 7.0], 55, "cm", A, [["SAMPLE B · FLOOD DEPTH", A]]),
    num([7.2, 13.0], 20, "cm", C, [["SAMPLE A", C], ["SAMPLE B · 55 cm", A]], count=False),
    txt([13.4, 17.6], [["A number doesn't tell you what to move.", Wt]], size=56),
    txt([18.4, 23.8], [["Waterline", Wt]], size=140, xy=[110, 360]),
    txt([18.8, 23.8], [["See the flood before it finds you.", C]], size=54, xy=[110, 540], maxw=880),
    dict(type="ruler", t=[24.0, 51.0], rise=[24.5, 30.0], **{"from": 0, "to": 20}),
    txt([24.2, 31.5], [["REAL SCALE", C], ["Shelf rows at 42, 80 and 116 cm", Wt]], font="mono", size=30, xy=[110, 200]),
    num([32.2, 41.4], "0/4", None, A, [["READY · ITEMS ABOVE THE LINE", A]], count=False, size=220, xy=[110, 260]),
    num([41.5, 45.0], "1/4", None, G, [["FIRST AID · DRY", G]], count=False, size=220, xy=[110, 260]),
    num([45.2, 50.8], "DRY", None, G, [["SAMPLE A · 20 cm", C]], count=False, size=220, xy=[110, 260]),
    dict(type="ruler", t=[51.8, 58.9], rise=[52.2, 57.0], **{"from": 20, "to": 55}),
    num([51.8, 58.8], 55, "cm", A, [["SAMPLE B", A]], count=False, slam=True, xy=[110, 240]),
    dict(type="bars", t=[59.0, 66.8], xy=[110, 300]),
    txt([67.2, 72.0], [["Fifty-five isn't a number.", Wt], ["It's your bottom shelf.", A]], size=68, xy=[110, 380]),
    num([80.0, 89.6], 116, "cm", C, [["TOP SHELF ROW", Wt], ["MOVE ITEMS HIGHER", C]], count=False, size=240, xy=[110, 260]),
    num([90.4, 96.8], "4/4", None, G, [["DRILL COMPLETE", G], ["UPPER CUBES · DRY", G]], count=False, size=240, xy=[110, 240]),
    txt([97.6, 103.8], [["WALK MY STREET", C], ["The risks you can't see, drawn where you stand.", Wt]], font="sans", size=56, xy=[110, 320]),
    num([104.2, 110.8], 44, "°C", A, [["OPEN PAVING · SAMPLE", A]], size=220, xy=[110, 140]),
    num([105.4, 110.8], 34, "°C", C, [["SHADE · SAMPLE", C]], size=220, xy=[110, 560]),
    num([111.2, 114.4], "AQI 160", None, Wt, [["AIR · SAMPLE", Wt]], count=False, size=200, xy=[110, 280]),
    num([114.6, 117.8], 35, "cm", C, [["FLOOD DEPTH AT THE KERB · SAMPLE", C]], size=240, xy=[110, 260]),
    txt([118.0, 124.8], [["PIN WHAT YOU NOTICE", C], ["Standing water. No shade.", Wt], ["Share to city map: simulated, not sent.", Wt]], font="sans", size=50, xy=[110, 300]),
    dict(type="montage", t=[125.0, 139.0]),
    num([139.4, 145.8], 55, "cm", Wt, [["NOW YOU CAN POINT TO IT", G]], count=False, size=240, xy=[110, 160]),
    dict(type="glyph", t=[140.0, 145.8], xy=[150, 560]),
    dict(type="end", t=[146.2, 152.0], fi=0.6, fo=0.8),
]
leaf_rows = [f"run{r} {s}" for r in (1, 2, 3) for s in ("room_drill", "street_layers", "compare_extents")]
skills = ["lens-studio-router", "scene-construction", "materials", "shader-graph", "build-mesh", "build-sfx", "specs-leaf-write-scenarios", "preview-inspection"]
plan = dict(dur=DUR, shots=shots, cards=cards, leaf_rows=leaf_rows, skills=skills, montage=[125.0, 139.0])
json.dump(plan, open("stage/plan.json", "w"), indent=1, ensure_ascii=False)

# ---------- audio ----------
SR = 48000; N = int(DUR * SR)
def rd(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, dtype=np.float32).reshape(-1, 2).T.copy()
def place(buf, x, at, g=1.0):
    i = int(at * SR); j = min(N, i + x.shape[1])
    if j > i: buf[:, i:j] += g * x[:, :j - i]
db = lambda d: 10 ** (d / 20)
VO = [("V01", 1.4), ("V02", 3.4), ("V03", 7.4), ("V04", 12.3), ("V05", 24.4), ("V06", 32.4), ("V07", 39.4), ("V08", 46.0),
      ("V09", 51.8), ("V10", 59.3), ("V11", 67.4), ("V12", 91.0), ("V13", 97.8), ("V14", 104.4), ("V15", 111.4), ("V16", 118.4),
      ("V17", 125.4), ("V18", 140.4)]
lines = json.load(open("vo/lines.json"))["lines"]
vo = np.zeros((2, N)); spans = []
for n, s in VO:
    x = rd(f"vo/{n}.wav"); place(vo, x, s); spans.append((n, s, s + x.shape[1] / SR))
for a, b in zip(spans, spans[1:]):
    assert a[2] <= b[1], f"overlap {a} {b}"
SFX = "../../../Where the Water Reaches/Assets/GeneratedSFX/"
fx = np.zeros((2, N))
hits = [("hover", 1.8, -10), ("confirm", 2.1, -12), ("hover", 9.0, -10), ("confirm", 9.3, -12), ("hover", 15.2, -10), ("confirm", 15.5, -10),
        ("water_rise", 19.0, -8), ("grab", 39.8, -8), ("place", 41.2, -8), ("confirm", 41.5, -6), ("ready", 45.3, -10),
        ("water_rise", 52.0, -6), ("flooded", 59.4, -6), ("grab", 84.0, -10), ("place", 86.5, -10), ("confirm", 86.8, -8),
        ("finale", 90.0, -3), ("hover", 104.0, -12), ("confirm", 111.2, -12), ("confirm", 114.6, -12), ("place", 118.2, -10), ("confirm", 120.0, -10),
        ("hover", 139.6, -12), ("confirm", 139.9, -12)]
for n, t, g in hits: place(fx, rd(SFX + n + ".wav"), t, db(g))
rain = rd(SFX + "rain_bed.wav")
rb = np.tile(rain, (1, int(np.ceil(60 * SR / rain.shape[1]))))[:, :int(72 * SR)]
env = np.ones(rb.shape[1]); f = int(2 * SR); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
place(fx, rb * env, 24.0, db(-20))
mus = np.zeros((2, N)); place(mus, rd("music/bed.mp3"), 0.0, db(-8))
# hard silence 51.0-51.8 (music + fx), with short ramps
def gate(buf, a, b, r=0.05):
    i, j, k = int(a * SR), int(b * SR), int(r * SR)
    buf[:, i - k:i] *= np.linspace(1, 0, k); buf[:, i:j] = 0; buf[:, j:j + k] *= np.linspace(0, 1, k)
gate(mus, 51.0, 51.8); gate(fx, 51.0, 51.8)
fi = int(1.0 * SR); mus[:, :fi] *= np.linspace(0, 1, fi); fo = int(1.2 * SR); mus[:, N - fo:] *= np.linspace(1, 0, fo)
lp = lambda x, fc: signal.lfilter(*signal.butter(1, fc / (SR / 2)), x)
ev = maximum_filter1d(lp(np.abs(vo).mean(0), 12), int(0.25 * SR)); ev = np.clip(ev / max(1e-6, ev.max() * 0.15), 0, 1)
duck = 1 - (1 - db(-10)) * np.clip(lp(ev, 8), 0, 1)
mix = vo + fx * 0.9 + mus * duck
meter = pyln.Meter(SR); L = meter.integrated_loudness(mix.T); mix *= db(-14 - L)
pk = np.abs(mix).max(); lim = db(-1.5)
if pk > lim: mix = np.tanh(mix / lim) * lim
print("loudness in", round(L, 1), "-> after", round(meter.integrated_loudness(mix.T), 1), "peak dB", round(20 * np.log10(np.abs(mix).max()), 2))
sf.write("stage/mix.wav", mix.T.astype(np.float32), SR, subtype="PCM_24")

def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
srt = "".join(f"{k}\n{ts(a)} --> {ts(b)}\n{lines[n]['text']}\n\n" for k, (n, a, b) in enumerate(spans, 1))
open("../captions.srt", "w").write(srt)
json.dump([dict(n=n, start=round(a, 2), end=round(b, 2), text=lines[n]["text"]) for n, a, b in spans], open("placement.json", "w"), indent=1)
print("ok", len(spans), "lines; last ends", round(spans[-1][2], 2))
