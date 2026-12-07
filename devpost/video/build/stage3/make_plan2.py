"""v2 plan: pain open + turn + v1 body (re-timed) + vision + designed montage + close. Run in stage2/: writes plan.json, mix.wav, captions.srt, placement.json."""
import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal
from scipy.ndimage import maximum_filter1d
V1 = json.load(open("plan_v1.json"))
DUR = 167.8
# (v1_start, v1_end, new_start)
SEG = [(12.0, 86.0, 19.0), (90.0, 111.0, 93.0), (118.0, 125.0, 114.0), (139.2, 145.0, 157.5), (146.0, 150.5, 163.3)]
VIS = (121.0, 145.0); MON = (145.0, 157.5)
def mp(t):
    for a, b, n in SEG:
        if a <= t < b: return t - a + n
    return None
shots = [dict(t0=0, t1=14.4, kind="none", design=1),
         dict(t0=14.4, t1=25.0, kind="video", src="H01.mp4", **{"in": 1.0}, slug="LENS STUDIO PREVIEW · SPECS 27 · EVENING ROOM")]
for s in V1["shots"]:
    for a, b, n in SEG:
        lo, hi = max(a, s["t0"]), min(b, s["t1"])
        if hi - lo < 0.05 or (a == 12.0 and s["t0"] < 18): continue
        ns = dict(s); ns["t0"], ns["t1"] = round(lo - a + n, 3), round(hi - a + n, 3); ns.pop("_rect", None)
        if s["kind"] == "video":
            ns["in"] = s["in"] + (lo - s["t0"])
            if "use" in s: ns["use"] = max(0.1, s["use"] - (lo - s["t0"]))
        shots.append(ns)
shots += [dict(t0=VIS[0], t1=VIS[1], kind="none", design=1), dict(t0=MON[0], t1=MON[1], kind="none", design=1)]
shots.sort(key=lambda s: s["t0"])
# fix the gap/overlap at the H01->H02 junction (v1 18 -> 25)
for x, y in zip(shots, shots[1:]):
    assert abs(x["t1"] - y["t0"]) < 0.01, (x, y)
assert abs(shots[-1]["t1"] - DUR) < 0.01, shots[-1]
cards = []
for c in V1["cards"]:
    if c["type"] in ("montage",): continue
    n0 = mp(c["t"][0])
    if n0 is None: continue
    seg = next(s for s in SEG if s[0] <= c["t"][0] < s[1]); off = seg[2] - seg[0]
    cc = dict(c); cc["t"] = [c["t"][0] + off, min(c["t"][1], seg[1] - 0.05) + off]
    if "rise" in c: cc["rise"] = [c["rise"][0] + off, c["rise"][1] + off]
    if c["type"] == "end": cc["type"] = "end2"
    cards.append(cc)
C, Wt = [95, 227, 255], [242, 247, 249]
cards += [dict(type="pain", t=[0, 14.6], fi=0, fo=0.8), dict(type="whatif", t=[14.6, 18.8], fi=0.5, fo=0.5),
          dict(type="vision", t=list(VIS), fi=0.6, fo=0.6), dict(type="montage2", t=list(MON), fi=0.5, fo=0.5)]
plan = dict(dur=DUR, shots=shots, cards=cards, leaf_rows=V1["leaf_rows"], montage=list(MON), vis=list(VIS), extra=json.load(open("extra.json")))
json.dump(plan, open("plan.json", "w"), indent=1, ensure_ascii=False)

# ---------- audio ----------
SR = 48000; N = int(DUR * SR)
def rd(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, dtype=np.float32).reshape(-1, 2).T.copy()
def trim(x, th=10 ** (-42 / 20)):
    e = np.abs(x).max(0) > th; i = max(0, np.argmax(e) - int(0.03 * SR)); j = min(x.shape[1], x.shape[1] - np.argmax(e[::-1]) + int(0.12 * SR))
    y = x[:, i:j].copy(); k = int(0.04 * SR); y[:, -k:] *= np.linspace(1, 0, k); return y
def place(buf, x, at, g=1.0):
    i = int(at * SR); j = min(N, i + x.shape[1])
    if j > i: buf[:, i:j] += g * x[:, :j - i]
db = lambda d: 10 ** (d / 20)
meter = pyln.Meter(SR)
old = json.load(open("vo/lines.json"))["lines"]
ref = np.mean([meter.integrated_loudness(rd(f"vo/V0{k}.wav").T) for k in (4, 5, 6)])
NEW = {"P1": (1.0, "The water came in at night."), "P2": (3.6, "The documents were on the bottom shelf."),
       "P3": (7.7, "About 1.8 billion people live where a once-in-a-century flood would reach them."),
       "W1": (14.7, "What if you could see it, right where you stand?"),
       "X2": (121.4, "Risk you can see where you stand. Before it arrives."),
       "X3": (127.0, "The mission: make the invisible threats around us impossible to ignore, with every citizen a sensor."),
       "X4": (136.2, "So the next time the water comes at night, no one has to guess how high it will reach.")}
vo = np.zeros((2, N)); spans = []
for n, (s, text) in NEW.items():
    x = trim(rd(f"vo2/{n}.mp3")); L = meter.integrated_loudness(x.T); x *= db(ref - L)
    place(vo, x, s); spans.append((n, s, s + x.shape[1] / SR, text))
V1VO = [("V04", 12.3), ("V05", 24.4), ("V06", 32.4), ("V07", 39.4), ("V08", 46.0), ("V09", 51.8), ("V10", 59.3), ("V11", 67.4), ("V12", 91.0),
        ("V13", 97.8), ("V14", 104.4), ("V16", 118.4), ("V18", 140.4)]
for n, s in V1VO:
    x = rd(f"vo/{n}.wav"); t = mp(s); place(vo, x, t); spans.append((n, t, t + x.shape[1] / SR, old[n]["text"]))
x = rd("vo/V17.wav"); place(vo, x, 145.4); spans.append(("V17", 145.4, 145.4 + x.shape[1] / SR, old["V17"]["text"]))
spans.sort(key=lambda s: s[1])
for a, b in zip(spans, spans[1:]):
    assert a[2] <= b[1] + 0.02, f"overlap {a} {b}"
print([(n, round(a, 2), round(b, 2)) for n, a, b, _ in spans])
SFX = "sfx/"
fx = np.zeros((2, N))
hits = [("hover", 15.2, -10), ("confirm", 15.5, -10), ("water_rise", 19.0, -8), ("grab", 39.8, -8), ("place", 41.2, -8), ("confirm", 41.5, -6), ("ready", 45.3, -10),
        ("water_rise", 52.0, -6), ("flooded", 59.4, -6), ("grab", 84.0, -10), ("finale", 90.0, -3), ("hover", 104.0, -12),
        ("place", 118.2, -10), ("confirm", 120.0, -10), ("hover", 139.6, -12), ("confirm", 139.9, -12)]
for n, t, g in hits:
    nt = mp(t)
    if nt is not None: place(fx, rd(SFX + n + ".wav"), nt, db(g))
rain = rd(SFX + "rain_bed.wav")
def bed(t0, length, g, fin=2.0, fout=2.0):
    rb = np.tile(rain, (1, int(np.ceil(length * SR / rain.shape[1])) + 1))[:, :int(length * SR)]
    env = np.ones(rb.shape[1]); a, b = int(fin * SR), int(fout * SR); env[:a] = np.linspace(0, 1, a); env[-b:] = np.linspace(1, 0, b)
    place(fx, rb * env, t0, db(g))
bed(0.0, 16.0, -17, fin=1.2, fout=3.0)      # the night: rain under the open
bed(6.0, 2.0, -15, fin=0.6, fout=0.8)       # the breath (P2 -> P3) swells a little
bed(31.0, 70.0, -20)
mus = np.zeros((2, N)); m = rd("music/bed.mp3"); place(mus, m, 14.4, db(-8))
fi = int(1.6 * SR); i0 = int(14.4 * SR); mus[:, i0:i0 + fi] *= np.linspace(0, 1, fi)
def gate(buf, a, b, r=0.05):
    i, j, k = int(a * SR), int(b * SR), int(r * SR)
    buf[:, i - k:i] *= np.linspace(1, 0, k); buf[:, i:j] = 0; buf[:, j:j + k] *= np.linspace(0, 1, k)
gate(mus, mp(51.0), mp(51.8)); gate(fx, mp(51.0), mp(51.8))
fo = int(1.4 * SR); mus[:, N - fo:] *= np.linspace(1, 0, fo)
lp = lambda x, fc: signal.lfilter(*signal.butter(1, fc / (SR / 2)), x)
ev = maximum_filter1d(lp(np.abs(vo).mean(0), 12), int(0.25 * SR)); ev = np.clip(ev / max(1e-6, ev.max() * 0.15), 0, 1)
duck = 1 - (1 - db(-10)) * np.clip(lp(ev, 8), 0, 1)
mix = vo + fx * 0.9 + mus * duck
L = meter.integrated_loudness(mix.T); mix *= db(-14 - L)
pk = np.abs(mix).max(); lim = db(-1.5)
if pk > lim: mix = np.tanh(mix / lim) * lim
print("loudness", round(meter.integrated_loudness(mix.T), 1), "peak", round(20 * np.log10(np.abs(mix).max()), 2))
sf.write("mix.wav", mix.T.astype(np.float32), SR, subtype="PCM_24")
def ts(t): m_ = int(t // 60); s = t % 60; return f"00:{m_:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
open("captions.srt", "w").write("".join(f"{k}\n{ts(a)} --> {ts(b)}\n{tx}\n\n" for k, (n, a, b, tx) in enumerate(spans, 1)))
json.dump([dict(n=n, start=round(a, 2), end=round(b, 2), text=tx) for n, a, b, tx in spans], open("placement.json", "w"), indent=1)
print("ok", len(spans))
